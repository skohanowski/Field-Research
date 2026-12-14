
# aider chat started at 2026-12-07 03:05:55

> Aider v0.86.3.dev+less  
> Model: openai/local-flash-next-iq3-hip with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added lib.rs to the chat.  

#### # Instructions  
####   
#### Implement an evaluator for a very simple subset of Forth.  
####   
#### [Forth][forth]  
#### is a stack-based programming language.  
#### Implement a very basic evaluator for a small subset of Forth.  
####   
#### Your evaluator has to support the following words:  
####   
#### - `+`, `-`, `*`, `/` (integer arithmetic)  
#### - `DUP`, `DROP`, `SWAP`, `OVER` (stack manipulation)  
####   
#### Your evaluator also has to support defining new words using the customary syntax: `: word-name definition ;`.  
####   
#### To keep things simple the only data type you need to support is signed integers of at least 16 bits size.  
####   
#### You should use the following rules for the syntax: a number is a sequence of one or more (ASCII) digits, a word is a sequence of one or more letters, digits, symbols or punctuation that is not a number.  
#### (Forth probably uses slightly different rules, but this is close enough.)  
####   
#### Words are case-insensitive.  
####   
#### [forth]: https://en.wikipedia.org/wiki/Forth_%28programming_language%29  
#### # Instructions append  
####   
#### Note the additional test case in `tests/alloc-attack.rs`. It tests against  
#### algorithmically inefficient implementations. Because of that, it usually times  
#### out online instead of outright failing, leading to a less helpful error message.  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: lib.rs  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

To implement the Forth evaluator, I need to replace the `todo!()` stubs in `lib.rs` with a working implementation.

Key requirements:
1.  **State**: The `Forth` struct needs to hold a stack (`Vec<Value>`) and a dictionary of user-defined words (`HashMap<String, Vec<String>>`).
2.  **Case Insensitivity**: All words should be converted to lowercase for processing.
3.  **Word Definition**: Support `: word-name definition ;`. Words can redefine previous words. To handle this efficiently and correctly (especially regarding the "alloc-attack" test which implies we shouldn't expand definitions recursively at definition time if it leads to exponential blowup, or rather, we should store definitions as tokens and expand them during evaluation, or store them in a way that avoids deep recursion issues), a common approach is to store the definition as a list of tokens. When a word is used, we look it up. If it's a user word, we push its tokens onto a processing stack or evaluate them recursively. However, simple recursive evaluation can hit stack limits or be slow if definitions are deep. A better approach for the "alloc-attack" is to ensure that when we define a word, we don't just store the string, but we might need to resolve it against current definitions? No, standard Forth semantics are that definitions are resolved at definition time? Actually, in many simple implementations, definitions are stored as-is and resolved at runtime. But if `A` is defined as `1 2`, and then `B` is defined as `A A`, and then `A` is redefined as `3`, does `B` use the old `A` or new `A`? In standard Forth, definitions are resolved at definition time. So if `B` is defined as `A A`, it captures the current definition of `A`.
    *   Let's check the "alloc-attack" hint. It usually refers to cases where naive expansion causes exponential memory/time. If we store definitions as `Vec<String>` and expand them recursively during evaluation, `: A 1 2 ; : B A A ; : C B B ; ...` leads to exponential expansion.
    *   To avoid this, we should resolve definitions at definition time. When defining `: word def ;`, we should expand any user-defined words in `def` into their current underlying primitive tokens (or previously resolved definitions) before storing them. This ensures that the stored definition for a word only contains primitives and numbers, or at least a flat list that doesn't require recursive expansion at runtime.
    *   Wait, if we resolve at definition time, `: A 1 2 ; : B A A ;` -> `B` becomes `1 2 1 2`. If we then redefine `A` as `3`, `B` remains `1 2 1 2`. This matches standard Forth behavior.
    *   So, `new_word` logic:
        1. Parse tokens between `:` and `;`.
        2. Validate word name (not a number).
        3. Expand the definition tokens: for each token, if it's a user-defined word, replace it with the tokens of that word's current definition. If it's a primitive or number, keep it.
        4. Store the expanded list in the dictionary.
    *   This prevents exponential blowup during evaluation because definitions are flattened.

4.  **Evaluation**:
    *   Split input by whitespace.
    *   Process tokens one by one.
    *   If token is a number, push to stack.
    *   If token is a primitive (`+`, `-`, `*`, `/`, `dup`, `drop`, `swap`, `over`), execute it.
    *   If token is a user-defined word, look it up in the dictionary and execute its stored (already expanded) tokens. Since we expanded at definition time, these tokens are guaranteed to be primitives or numbers. We can just iterate over them and execute them.

5.  **Primitives**:
    *   `+`: pop 2, push sum.
    *   `-`: pop 2, push second - first.
    *   `*`: pop 2, push product.
    *   `/`: pop 2, push second / first. Check for division by zero.
    *   `dup`: pop 1, push it twice.
    *   `drop`: pop 1.
    *   `swap`: pop 2, push first then second.
    *   `over`: pop 2, push second, then second, then first. (i.e., copy the second item from top).

6.  **Error Handling**:
    *   `StackUnderflow`: If an operation requires more items than available.
    *   `DivisionByZero`: If `/` is called with 0 as divisor.
    *   `UnknownWord`: If a token is not a number, primitive, or defined word.
    *   `InvalidWord`: If a word definition is invalid (e.g., defining a number, or empty definition? The prompt says "InvalidWord" exists. Usually defining a number is invalid. Also, if a definition contains an unknown word, that might be `UnknownWord` at definition time? Or `InvalidWord`? Let's assume `UnknownWord` for undefined words during eval, and `InvalidWord` for bad syntax in definitions like `: 1 2 ;`).

Let's refine the "resolve at definition time" strategy.
When `: foo bar baz ;` is encountered:
- `bar` and `baz` are looked up. If they are user words, their definitions are retrieved.
- The new definition for `foo` is the concatenation of the resolved definitions of `bar` and `baz`.
- This ensures `foo`'s definition is a flat list of primitives/numbers.

Implementation details:
- `Forth` struct:
  - `stack: Vec<Value>`
  - `words: HashMap<String, Vec<String>>` (stores resolved definitions)

- `eval`:
  - Tokenize input.
  - Iterate tokens.
  - If `:` is found, start definition mode. Collect tokens until `;`.
  - If definition mode is active, handle definition.
  - Else, handle execution.

Wait, the input is a string. We can split by whitespace.
We need to handle the state of being inside a definition `: ... ;`.

Let's write the code.

```rust
use std::collections::HashMap;

pub type Value = i32;
pub type Result = std::result::Result<(), Error>;

pub struct Forth {
    stack: Vec<Value>,
    words: HashMap<String, Vec<String>>,
}

#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    DivisionByZero,
    StackUnderflow,
    UnknownWord,
    InvalidWord,
}

impl Forth {
    pub fn new() -> Forth {
        Forth {
            stack: Vec::new(),
            words: HashMap::new(),
        }
    }

    pub fn stack(&self) -> &[Value] {
        &self.stack
    }

    pub fn eval(&mut self, input: &str) -> Result {
        let mut tokens: Vec<String> = input
            .split_whitespace()
            .map(|s| s.to_lowercase())
            .collect();
        
        let mut i = 0;
        while i < tokens.len() {
            let <word> = &tokens[i];
            
            if token == ":" {
                // Start definition
                i += 1;
                if i >= tokens.len() {
                    return Err(Error::InvalidWord);
                }
                let word_name = &tokens[i];
                
                // Check if word name is a number
                if word_name.parse::<Value>().is_ok() {
                    return Err(Error::InvalidWord);
                }
                
                i += 1;
                let mut definition = Vec::new();
                let mut found_semicolon = false;
                
                while i < tokens.len() {
                    if tokens[i] == ";" {
                        found_semicolon = true;
                        break;
                    }
                    definition.push(tokens[i].clone());
                    i += 1;
                }
                
                if !found_semicolon {
                    return Err(Error::InvalidWord);
                }
                
                if definition.is_empty() {
                    return Err(Error::InvalidWord);
                }
                
                // Resolve the definition
                let resolved_def = self.resolve_definition(&definition)?;
                
                self.words.insert(word_name.clone(), resolved_def);
            } else {
                // Execute token
                self.execute_token(token)?;
            }
            i += 1;
        }
        
        Ok(())
    }
    
    fn resolve_definition(&self, tokens: &[String]) -> Result<Vec<String>, Error> {
        let mut resolved = Vec::new();
        for token in tokens {
            if let Some(def) = self.words.get(token) {
                // If it's a user-defined word, append its resolved definition
                // Since we resolve at definition time, def is already flat
                resolved.extend(def.iter().cloned());
            } else {
                // Check if it's a primitive or number
                if self.is_primitive(token) || token.parse::<Value>().is_ok() {
                    resolved.push(token.clone());
                } else {
                    return Err(Error::UnknownWord);
                }
            }
        }
        Ok(resolved)
    }
    
    fn is_primitive(&self, word: &str) -> bool {
        matches!(word, "+" | "-" | "*" | "/" | "dup" | "drop" | "swap" | "over")
    }

    fn execute_token(&mut self, token: &str) -> Result {
        if let Some(def) = self.words.get(token) {
            // Execute user-defined word
            // The definition is already resolved to primitives/numbers
            for sub_token in def {
                self.execute_token(sub_token)?;
            }
            return Ok(());
        }
        
        if let Ok(num) = token.parse::<Value>() {
            self.stack.push(num);
            return Ok(());
        }
        
        match token {
            "+" => self.binary_op(|a, b| a + b),
            "-" => self.binary_op(|a, b| b - a),
            "*" => self.binary_op(|a, b| a * b),
            "/" => self.div_op(),
            "dup" => self.dup(),
            "drop" => self.drop(),
            "swap" => self.swap(),
            "over" => self.over(),
            _ => Err(Error::UnknownWord),
        }
    }
    
    fn binary_op<F>(&mut self, op: F) -> Result 
    where 
        F: Fn(Value, Value) -> Value 
    {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let b = self.stack.pop().unwrap();
        let a = self.stack.pop().unwrap();
        self.stack.push(op(a, b));
        Ok(())
    }
    
    fn div_op(&mut self) -> Result {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let b = self.stack.pop().unwrap();
        let a = self.stack.pop().unwrap();
        if b == 0 {
            return Err(Error::DivisionByZero);
        }
        self.stack.push(a / b);
        Ok(())
    }
    
    fn dup(&mut self) -> Result {
        if self.stack.is_empty() {
            return Err(Error::StackUnderflow);
        }
        let val = *self.stack.last().unwrap();
        self.stack.push(val);
        Ok(())
    }
    
    fn drop(&mut self) -> Result {
        if self.stack.is_empty() {
            return Err(Error::StackUnderflow);
        }
        self.stack.pop();
        Ok(())
    }
    
    fn swap(&mut self) -> Result {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let len = self.stack.len();
        self.stack.swap(len - 1, len - 2);
        Ok(())
    }
    
    fn over(&mut self) -> Result {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let val = self.stack[self.stack.len() - 2];
        self.stack.push(val);
        Ok(())
    }
}
```

One detail: `resolve_definition` returns `Result<Vec<String>, Error>`. The `Result` type alias in the file is `std::result::Result<(), Error>`. I should use the full path or adjust. The helper function isn't public, so I can use `std::result::Result<Vec<String>, Error>` or just `Result<Vec<String>, Error>` if I import it or use the full path. The file defines `pub type Result = std::result::Result<(), Error>;`. So `Result` is specifically for `()`. I should use `std::result::Result<Vec<String>, Error>` for the helper.

Also, `execute_token` calls itself recursively for user words. Since definitions are resolved to flat lists of primitives/numbers, this recursion depth is limited to the length of the definition, which is fine. However, if a user word calls another user word, `execute_token` will look it up in `self.words`. But wait, if I resolved definitions at definition time, then `self.words` contains only flat lists of primitives/numbers. So `execute_token` for a user word will iterate over its tokens, which are primitives/numbers. It will NOT encounter another user word token because they were expanded. So the recursive call `self.execute_token(sub_token)` will always hit the primitive/number branch. This is correct and efficient.

Let's double check the `resolve_definition` logic.
If `words` has `A -> ["1", "2"]`.
Defining `B` as `A A`.
`resolve_definition(["A", "A"])`:
- Token "A": found in `words`. Extend `resolved` with `["1", "2"]`.
- Token "A": found in `words`. Extend `resolved` with `["1", "2"]`.
- Result: `["1", "2", "1", "2"]`.
Store `B -> ["1", "2", "1", "2"]`.

If we then redefine `A` as `3`.
`words` now has `A -> ["3"]`, `B -> ["1", "2", "1", "2"]`.
Executing `B` pushes 1, 2, 1, 2. Correct.

If we define `C` as `B`.
`resolve_definition(["B"])`:
- Token "B": found in `words`. Extend with `["1", "2", "1", "2"]`.
- Result: `["1", "2", "1", "2"]`.
Store `C -> ["1", "2", "1", "2"]`.

This seems robust against the alloc attack because the expansion happens once at definition time, and the stored definitions are flat. The size of the stored definition for `C` is proportional to the size of `B`'s definition, which is proportional to `A`'s definition. It's linear in the number of tokens in the source code, not exponential in the nesting depth.

One edge case: `: A A ;`.
`resolve_definition(["A"])`.
If `A` is not yet defined, it's not in `words`. It's not a primitive. It's not a number. Returns `UnknownWord`.
If `A` IS defined, say `A -> ["1"]`.
`resolve_definition(["A"])` returns `["1"]`.
So `: A A ;` redefines `A` to `["1"]`. This is valid.

What if `: A B ;` and `B` is not defined? `UnknownWord`.

What if `: A 1 2 ; : B A ; : A 3 ; : C B ;`?
1. `A` -> `["1", "2"]`
2. `B` -> resolve `["A"]` -> `["1", "2"]`
3. `A` -> `["3"]`
4. `C` -> resolve `["B"]` -> `["1", "2"]` (because `B`'s definition is still `["1", "2"]`)
Executing `C` gives 1, 2. Correct.

The implementation looks solid.

lib.rs
```rust
use std::collections::HashMap;

pub type Value = i32;
pub type Result = std::result::Result<(), Error>;

pub struct Forth {
    stack: Vec<Value>,
    words: HashMap<String, Vec<String>>,
}

#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    DivisionByZero,
    StackUnderflow,
    UnknownWord,
    InvalidWord,
}

impl Forth {
    pub fn new() -> Forth {
        Forth {
            stack: Vec::new(),
            words: HashMap::new(),
        }
    }

    pub fn stack(&self) -> &[Value] {
        &self.stack
    }

    pub fn eval(&mut self, input: &str) -> Result {
        let mut tokens: Vec<String> = input
            .split_whitespace()
            .map(|s| s.to_lowercase())
            .collect();
        
        let mut i = 0;
        while i < tokens.len() {
            let <word> = &tokens[i];
            
            if token == ":" {
                // Start definition
                i += 1;
                if i >= tokens.len() {
                    return Err(Error::InvalidWord);
                }
                let word_name = &tokens[i];
                
                // Check if word name is a number
                if word_name.parse::<Value>().is_ok() {
                    return Err(Error::InvalidWord);
                }
                
                i += 1;
                let mut definition = Vec::new();
                let mut found_semicolon = false;
                
                while i < tokens.len() {
                    if tokens[i] == ";" {
                        found_semicolon = true;
                        break;
                    }
                    definition.push(tokens[i].clone());
                    i += 1;
                }
                
                if !found_semicolon {
                    return Err(Error::InvalidWord);
                }
                
                if definition.is_empty() {
                    return Err(Error::InvalidWord);
                }
                
                // Resolve the definition
                let resolved_def = self.resolve_definition(&definition)?;
                
                self.words.insert(word_name.clone(), resolved_def);
            } else {
                // Execute token
                self.execute_token(token)?;
            }
            i += 1;
        }
        
        Ok(())
    }
    
    fn resolve_definition(&self, tokens: &[String]) -> std::result::Result<Vec<String>, Error> {
        let mut resolved = Vec::new();
        for token in tokens {
            if let Some(def) = self.words.get(token) {
                // If it's a user-defined word, append its resolved definition
                // Since we resolve at definition time, def is already flat
                resolved.extend(def.iter().cloned());
            } else {
                // Check if it's a primitive or number
                if self.is_primitive(token) || token.parse::<Value>().is_ok() {
                    resolved.push(token.clone());
                } else {
                    return Err(Error::UnknownWord);
                }
            }
        }
        Ok(resolved)
    }
    
    fn is_primitive(&self, word: &str) -> bool {
        matches!(word, "+" | "-" | "*" | "/" | "dup" | "drop" | "swap" | "over")
    }

    fn execute_token(&mut self, token: &str) -> Result {
        if let Some(def) = self.words.get(token) {
            // Execute user-defined word
            // The definition is already resolved to primitives/numbers
            for sub_token in def {
                self.execute_token(sub_token)?;
            }
            return Ok(());
        }
        
        if let Ok(num) = token.parse::<Value>() {
            self.stack.push(num);
            return Ok(());
        }
        
        match token {
            "+" => self.binary_op(|a, b| a + b),
            "-" => self.binary_op(|a, b| b - a),
            "*" => self.binary_op(|a, b| a * b),
            "/" => self.div_op(),
            "dup" => self.dup(),
            "drop" => self.drop(),
            "swap" => self.swap(),
            "over" => self.over(),
            _ => Err(Error::UnknownWord),
        }
    }
    
    fn binary_op<F>(&mut self, op: F) -> Result 
    where 
        F: Fn(Value, Value) -> Value 
    {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let b = self.stack.pop().unwrap();
        let a = self.stack.pop().unwrap();
        self.stack.push(op(a, b));
        Ok(())
    }
    
    fn div_op(&mut self) -> Result {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let b = self.stack.pop().unwrap();
        let a = self.stack.pop().unwrap();
        if b == 0 {
            return Err(Error::DivisionByZero);
        }
        self.stack.push(a / b);
        Ok(())
    }
    
    fn dup(&mut self) -> Result {
        if self.stack.is_empty() {
            return Err(Error::StackUnderflow);
        }
        let val = *self.stack.last().unwrap();
        self.stack.push(val);
        Ok(())
    }
    
    fn drop(&mut self) -> Result {
        if self.stack.is_empty() {
            return Err(Error::StackUnderflow);
        }
        self.stack.pop();
        Ok(())
    }
    
    fn swap(&mut self) -> Result {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let len = self.stack.len();
        self.stack.swap(len - 1, len - 2);
        Ok(())
    }
    
    fn over(&mut self) -> Result {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let val = self.stack[self.stack.len() - 2];
        self.stack.push(val);
        Ok(())
    }
}
```

> Tokens: 1.2k sent, 5.1k received.  
> Applied edit to lib.rs  
```
   Compiling forth v1.7.0 (forth)
warning: variable does not need to be mutable
  --> src/lib.rs:32:13
   |
32 |         let mut tokens: Vec<String> = input
   |             ----^^^^^^
   |             |
   |             help: remove this `mut`
   |
   = note: `#[warn(unused_mut)]` (part of `#[warn(unused)]`) on by default

error[E0502]: cannot borrow `*self` as mutable because it is also borrowed as immutable
   --> src/lib.rs:117:17
    |
113 |         if let Some(def) = self.words.get(token) {
    |                            ---------- immutable borrow occurs here
...
116 |             for sub_token in def {
    |                              --- immutable borrow later used here
117 |                 self.execute_token(sub_token)?;
    |                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ mutable borrow occurs here

For more information about this error, try `rustc --explain E0502`.
warning: `forth` (lib) generated 1 warning
error: could not compile `forth` (lib) due to 1 previous error; 1 warning emitted
warning: build failed, waiting for other jobs to finish...
warning: `forth` (lib test) generated 1 warning (1 duplicate)
error: could not compile `forth` (lib test) due to 1 previous error; 1 warning emitted

```
####    Compiling forth v1.7.0 (forth)  
#### warning: variable does not need to be mutable  
####   --> src/lib.rs:32:13  
####    |  
#### 32 |         let mut tokens: Vec<String> = input  
####    |             ----^^^^^^  
####    |             |  
####    |             help: remove this `mut`  
####    |  
####    = note: `#[warn(unused_mut)]` (part of `#[warn(unused)]`) on by default  
####   
#### error[E0502]: cannot borrow `*self` as mutable because it is also borrowed as immutable  
####    --> src/lib.rs:117:17  
####     |  
#### 113 |         if let Some(def) = self.words.get(token) {  
####     |                            ---------- immutable borrow occurs here  
#### ...  
#### 116 |             for sub_token in def {  
####     |                              --- immutable borrow later used here  
#### 117 |                 self.execute_token(sub_token)?;  
####     |                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ mutable borrow occurs here  
####   
#### For more information about this error, try `rustc --explain E0502`.  
#### warning: `forth` (lib) generated 1 warning  
#### error: could not compile `forth` (lib) due to 1 previous error; 1 warning emitted  
#### warning: build failed, waiting for other jobs to finish...  
#### warning: `forth` (lib test) generated 1 warning (1 duplicate)  
#### error: could not compile `forth` (lib test) due to 1 previous error; 1 warning emitted  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in lib.rs to resolve the errors.  

To fix the compilation errors, I need to address two issues in `lib.rs`:

1.  **Borrow Checker Error (`E0502`)**: In `execute_token`, we borrow `self.words` immutably to get the definition (`def`), and then try to call `self.execute_token` (which takes `&mut self`) inside the loop iterating over `def`. This is not allowed because `def` borrows `self.words` which is part of `self`.
    *   **Fix**: Clone the definition vector before iterating over it. This breaks the borrow on `self.words` so we can mutate `self` (the stack) while executing the tokens. Since definitions are resolved to flat lists of primitives/numbers at definition time, cloning them is efficient enough and avoids the borrow conflict.

2.  **Unused Mut Warning**: The variable `tokens` in `eval` is declared as `mut` but never mutated directly (we only read from it and use an index `i`).
    *   **Fix**: Remove the `mut` keyword from `let mut tokens`.

Here is the updated `lib.rs`:

lib.rs
```rust
use std::collections::HashMap;

pub type Value = i32;
pub type Result = std::result::Result<(), Error>;

pub struct Forth {
    stack: Vec<Value>,
    words: HashMap<String, Vec<String>>,
}

#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    DivisionByZero,
    StackUnderflow,
    UnknownWord,
    InvalidWord,
}

impl Forth {
    pub fn new() -> Forth {
        Forth {
            stack: Vec::new(),
            words: HashMap::new(),
        }
    }

    pub fn stack(&self) -> &[Value] {
        &self.stack
    }

    pub fn eval(&mut self, input: &str) -> Result {
        let tokens: Vec<String> = input
            .split_whitespace()
            .map(|s| s.to_lowercase())
            .collect();
        
        let mut i = 0;
        while i < tokens.len() {
            let <word> = &tokens[i];
            
            if token == ":" {
                // Start definition
                i += 1;
                if i >= tokens.len() {
                    return Err(Error::InvalidWord);
                }
                let word_name = &tokens[i];
                
                // Check if word name is a number
                if word_name.parse::<Value>().is_ok() {
                    return Err(Error::InvalidWord);
                }
                
                i += 1;
                let mut definition = Vec::new();
                let mut found_semicolon = false;
                
                while i < tokens.len() {
                    if tokens[i] == ";" {
                        found_semicolon = true;
                        break;
                    }
                    definition.push(tokens[i].clone());
                    i += 1;
                }
                
                if !found_semicolon {
                    return Err(Error::InvalidWord);
                }
                
                if definition.is_empty() {
                    return Err(Error::InvalidWord);
                }
                
                // Resolve the definition
                let resolved_def = self.resolve_definition(&definition)?;
                
                self.words.insert(word_name.clone(), resolved_def);
            } else {
                // Execute token
                self.execute_token(token)?;
            }
            i += 1;
        }
        
        Ok(())
    }
    
    fn resolve_definition(&self, tokens: &[String]) -> std::result::Result<Vec<String>, Error> {
        let mut resolved = Vec::new();
        for token in tokens {
            if let Some(def) = self.words.get(token) {
                // If it's a user-defined word, append its resolved definition
                // Since we resolve at definition time, def is already flat
                resolved.extend(def.iter().cloned());
            } else {
                // Check if it's a primitive or number
                if self.is_primitive(token) || token.parse::<Value>().is_ok() {
                    resolved.push(token.clone());
                } else {
                    return Err(Error::UnknownWord);
                }
            }
        }
        Ok(resolved)
    }
    
    fn is_primitive(&self, word: &str) -> bool {
        matches!(word, "+" | "-" | "*" | "/" | "dup" | "drop" | "swap" | "over")
    }

    fn execute_token(&mut self, token: &str) -> Result {
        if let Some(def) = self.words.get(token) {
            // Clone the definition to avoid borrowing self.words while mutating self
            let def_clone = def.clone();
            for sub_token in def_clone {
                self.execute_token(&sub_token)?;
            }
            return Ok(());
        }
        
        if let Ok(num) = token.parse::<Value>() {
            self.stack.push(num);
            return Ok(());
        }
        
        match token {
            "+" => self.binary_op(|a, b| a + b),
            "-" => self.binary_op(|a, b| b - a),
            "*" => self.binary_op(|a, b| a * b),
            "/" => self.div_op(),
            "dup" => self.dup(),
            "drop" => self.drop(),
            "swap" => self.swap(),
            "over" => self.over(),
            _ => Err(Error::UnknownWord),
        }
    }
    
    fn binary_op<F>(&mut self, op: F) -> Result 
    where 
        F: Fn(Value, Value) -> Value 
    {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let b = self.stack.pop().unwrap();
        let a = self.stack.pop().unwrap();
        self.stack.push(op(a, b));
        Ok(())
    }
    
    fn div_op(&mut self) -> Result {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let b = self.stack.pop().unwrap();
        let a = self.stack.pop().unwrap();
        if b == 0 {
            return Err(Error::DivisionByZero);
        }
        self.stack.push(a / b);
        Ok(())
    }
    
    fn dup(&mut self) -> Result {
        if self.stack.is_empty() {
            return Err(Error::StackUnderflow);
        }
        let val = *self.stack.last().unwrap();
        self.stack.push(val);
        Ok(())
    }
    
    fn drop(&mut self) -> Result {
        if self.stack.is_empty() {
            return Err(Error::StackUnderflow);
        }
        self.stack.pop();
        Ok(())
    }
    
    fn swap(&mut self) -> Result {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let len = self.stack.len();
        self.stack.swap(len - 1, len - 2);
        Ok(())
    }
    
    fn over(&mut self) -> Result {
        if self.stack.len() < 2 {
            return Err(Error::StackUnderflow);
        }
        let val = self.stack[self.stack.len() - 2];
        self.stack.push(val);
        Ok(())
    }
}
```

> Tokens: 7.9k sent, 1.7k received.  
> Applied edit to lib.rs  
```
   Compiling forth v1.7.0 (forth)
    Finished `test` profile [unoptimized + debuginfo] target(s) 
     Running unittests src/lib.rs (target/debug/deps/forth-1907e38dfb742bbf)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 

     Running tests/alloc-attack.rs (target/debug/deps/alloc_attack-f41a82e1ae7c6cf8)

running 1 test
test alloc_attack ... FAILED

failures:

---- alloc_attack stdout ----

thread 'alloc_attack' (4712) panicked at tests/alloc-attack.rs:62:5:
assertion failed: GLOBAL_ALLOCATOR.get_bytes_allocated() < 1024 * 1024
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    alloc_attack

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished 

error: test failed, to rerun pass `--test alloc-attack`

```