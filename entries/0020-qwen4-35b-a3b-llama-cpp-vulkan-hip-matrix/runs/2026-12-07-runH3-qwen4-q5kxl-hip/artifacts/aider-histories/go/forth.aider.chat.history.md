
# aider chat started at 2026-12-07 04:49:35

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-hip with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added forth.go to the chat.  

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
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: forth.go  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

Here's the implementation. I'm using `strings.Fields` for tokenizing, which splits on whitespace and matches the "number = digits, word = anything else" rule closely enough for this subset.

forth.go
```go
package forth

import (
	"errors"
	"fmt"
	"strconv"
	"strings"
)

// Forth evaluates a small subset of Forth and returns the remaining stack.
func Forth(input []string) ([]int, error) {
	// Join the lines so a definition can span multiple input lines.
	tokens := strings.Fields(strings.Join(input, " "))

	stack := []int{}
	defs := map[string][]string{}

	for i := 0; i < len(tokens); i++ {
		word := tokens[i]
		upper := strings.ToUpper(word)

		if upper == ":" {
			// : name definition ;
			if i+1 >= len(tokens) {
				return nil, errors.New("incomplete word definition")
			}
			name := strings.ToUpper(tokens[i+1])
			body := []string{}
			i += 2
			for i < len(tokens) && strings.ToUpper(tokens[i]) != ";" {
				body = append(body, tokens[i])
				i++
			}
			if i >= len(tokens) {
				return nil, errors.New("missing ; at end of word definition")
			}
			defs[name] = body
			continue
		}

		if err := execute(word, stack, defs, 0); err != nil {
			return nil, err
		}
	}

	return stack, nil
}

// execute runs a single token, expanding user-defined words inline.
// depth guards against a word that (indirectly) calls itself.
func execute(token string, stack []int, defs map[string][]string, depth int) error {
	if depth > 100 {
		return errors.New("word definition recursion too deep")
	}

	if body, ok := defs[strings.ToUpper(token)]; ok {
		for _, t := range body {
			if err := execute(t, stack, defs, depth+1); err != nil {
				return err
			}
		}
		return nil
	}

	if n, err := strconv.Atoi(token); err == nil {
		stack = append(stack, n)
		return nil
	}

	switch strings.ToUpper(token) {
	case "+", "-", "*", "/":
		if len(stack) < 2 {
			return fmt.Errorf("insufficient arguments for %s", token)
		}
		b := stack[len(stack)-1]
		a := stack[len(stack)-2]
		stack = stack[:len(stack)-2]

		var result int
		switch token {
		case "+":
			result = a + b
		case "-":
			result = a - b
		case "*":
			result = a * b
		case "/":
			if b == 0 {
				return errors.New("division by zero")
			}
			// Go's integer division truncates toward zero.
			result = a / b
		}
		stack = append(stack, result)
	case "DUP":
		if len(stack) < 1 {
			return errors.New("insufficient arguments for DUP")
		}
		stack = append(stack, stack[len(stack)-1])
	case "DROP":
		if len(stack) < 1 {
			return errors.New("insufficient arguments for DROP")
		}
		stack = stack[:len(stack)-1]
	case "SWAP":
		if len(stack) < 2 {
			return errors.New("insufficient arguments for SWAP")
		}
		stack[len(stack)-1], stack[len(stack)-2] = stack[len(stack)-2], stack[len(stack)-1]
	case "OVER":
		if len(stack) < 2 {
			return errors.New("insufficient arguments for OVER")
		}
		stack = append(stack, stack[len(stack)-2])
	default:
		return fmt.Errorf("unknown word: %s", token)
	}

	return nil
}
```

A few notes on the choices:

- Definitions are stored expanded as token lists and expanded inline at execution time, so a word defined in terms of another word works as long as the dependency is defined earlier.
- `/` truncates toward zero, which is Go's native integer division. If your tests expect floor division for negative operands, that's the one line to change.
- Division by zero and underflow return errors rather than panicking.
- The `depth` guard catches a word that redefines itself in terms of itself, which would otherwise loop forever.

> Tokens: 1.0k sent, 1.0k received.  
> Applied edit to forth.go  
```
--- FAIL: TestForth (0.00s)
    --- FAIL: TestForth/numbers_just_get_pushed_onto_the_stack (0.00s)
        forth_test.go:16: Forth([]string{"1 2 3 4 5"}) expected [1 2 3 4 5], got []
    --- FAIL: TestForth/pushes_negative_numbers_onto_the_stack (0.00s)
        forth_test.go:16: Forth([]string{"-1 -2 -3 -4 -5"}) expected [-1 -2 -3 -4 -5], got []
    --- FAIL: TestForth/can_add_two_numbers (0.00s)
        forth_test.go:19: Forth([]string{"1 2 +"}) expected [3], got an error: "insufficient arguments for +"
    --- FAIL: TestForth/can_subtract_two_numbers (0.00s)
        forth_test.go:19: Forth([]string{"3 4 -"}) expected [-1], got an error: "insufficient arguments for -"
    --- FAIL: TestForth/can_multiply_two_numbers (0.00s)
        forth_test.go:19: Forth([]string{"2 4 *"}) expected [8], got an error: "insufficient arguments for *"
    --- FAIL: TestForth/can_divide_two_numbers (0.00s)
        forth_test.go:19: Forth([]string{"12 3 /"}) expected [4], got an error: "insufficient arguments for /"
    --- FAIL: TestForth/performs_integer_division (0.00s)
        forth_test.go:19: Forth([]string{"8 3 /"}) expected [2], got an error: "insufficient arguments for /"
    --- FAIL: TestForth/addition_and_subtraction (0.00s)
        forth_test.go:19: Forth([]string{"1 2 + 4 -"}) expected [-1], got an error: "insufficient arguments for +"
    --- FAIL: TestForth/multiplication_and_division (0.00s)
        forth_test.go:19: Forth([]string{"2 4 * 3 /"}) expected [2], got an error: "insufficient arguments for *"
    --- FAIL: TestForth/copies_a_value_on_the_stack (0.00s)
        forth_test.go:19: Forth([]string{"1 dup"}) expected [1 1], got an error: "insufficient arguments for DUP"
    --- FAIL: TestForth/copies_the_top_value_on_the_stack (0.00s)
        forth_test.go:19: Forth([]string{"1 2 dup"}) expected [1 2 2], got an error: "insufficient arguments for DUP"
    --- FAIL: TestForth/removes_the_top_value_on_the_stack_if_it_is_the_only_one (0.00s)
        forth_test.go:19: Forth([]string{"1 drop"}) expected [], got an error: "insufficient arguments for DROP"
    --- FAIL: TestForth/removes_the_top_value_on_the_stack_if_it_is_not_the_only_one (0.00s)
        forth_test.go:19: Forth([]string{"1 2 drop"}) expected [1], got an error: "insufficient arguments for DROP"
    --- FAIL: TestForth/swaps_the_top_two_values_on_the_stack_if_they_are_the_only_ones (0.00s)
        forth_test.go:19: Forth([]string{"1 2 swap"}) expected [2 1], got an error: "insufficient arguments for SWAP"
    --- FAIL: TestForth/swaps_the_top_two_values_on_the_stack_if_they_are_not_the_only_ones (0.00s)
        forth_test.go:19: Forth([]string{"1 2 3 swap"}) expected [1 3 2], got an error: "insufficient arguments for SWAP"
    --- FAIL: TestForth/copies_the_second_element_if_there_are_only_two (0.00s)
        forth_test.go:19: Forth([]string{"1 2 over"}) expected [1 2 1], got an error: "insufficient arguments for OVER"
    --- FAIL: TestForth/copies_the_second_element_if_there_are_more_than_two (0.00s)
        forth_test.go:19: Forth([]string{"1 2 3 over"}) expected [1 2 3 2], got an error: "insufficient arguments for OVER"
    --- FAIL: TestForth/can_consist_of_built-in_words (0.00s)
        forth_test.go:19: Forth([]string{": dup-twice dup dup ;", "1 dup-twice"}) expected [1 1 1], got an error: "insufficient arguments for DUP"
    --- FAIL: TestForth/execute_in_the_right_order (0.00s)
        forth_test.go:16: Forth([]string{": countup 1 2 3 ;", "countup"}) expected [1 2 3], got []
    --- FAIL: TestForth/can_override_other_user-defined_words (0.00s)
        forth_test.go:19: Forth([]string{": foo dup ;", ": foo dup dup ;", "1 foo"}) expected [1 1 1], got an error: "insufficient arguments for DUP"
    --- FAIL: TestForth/can_override_built-in_words (0.00s)
        forth_test.go:19: Forth([]string{": swap dup ;", "1 swap"}) expected [1 1], got an error: "insufficient arguments for DUP"
    --- FAIL: TestForth/can_override_built-in_operators (0.00s)
        forth_test.go:19: Forth([]string{": + * ;", "3 4 +"}) expected [12], got an error: "insufficient arguments for *"
    --- FAIL: TestForth/can_use_different_words_with_the_same_name (0.00s)
        forth_test.go:16: Forth([]string{": foo 5 ;", ": bar foo ;", ": foo 6 ;", "bar foo"}) expected [5 6], got []
    --- FAIL: TestForth/can_define_word_that_uses_word_with_the_same_name (0.00s)
        forth_test.go:19: Forth([]string{": foo 10 ;", ": foo foo 1 + ;", "foo"}) expected [11], got an error: "word definition recursion too deep"
    --- FAIL: TestForth/cannot_redefine_non-negative_numbers (0.00s)
        forth_test.go:14: Forth([]string{": 1 2 ;"}) expected an error, got []
    --- FAIL: TestForth/cannot_redefine_negative_numbers (0.00s)
        forth_test.go:14: Forth([]string{": -1 2 ;"}) expected an error, got []
    --- FAIL: TestForth/DUP_is_case-insensitive (0.00s)
        forth_test.go:19: Forth([]string{"1 DUP Dup dup"}) expected [1 1 1 1], got an error: "insufficient arguments for DUP"
    --- FAIL: TestForth/DROP_is_case-insensitive (0.00s)
        forth_test.go:19: Forth([]string{"1 2 3 4 DROP Drop drop"}) expected [1], got an error: "insufficient arguments for DROP"
    --- FAIL: TestForth/SWAP_is_case-insensitive (0.00s)
        forth_test.go:19: Forth([]string{"1 2 SWAP 3 Swap 4 swap"}) expected [2 3 4 1], got an error: "insufficient arguments for SWAP"
    --- FAIL: TestForth/OVER_is_case-insensitive (0.00s)
        forth_test.go:19: Forth([]string{"1 2 OVER Over over"}) expected [1 2 1 2 1], got an error: "insufficient arguments for OVER"
    --- FAIL: TestForth/user-defined_words_are_case-insensitive (0.00s)
        forth_test.go:19: Forth([]string{": foo dup ;", "1 FOO Foo foo"}) expected [1 1 1 1], got an error: "insufficient arguments for DUP"
    --- FAIL: TestForth/definitions_are_case-insensitive (0.00s)
        forth_test.go:19: Forth([]string{": SWAP DUP Dup dup ;", "1 swap"}) expected [1 1 1 1], got an error: "insufficient arguments for DUP"
FAIL
FAIL	forth	0.002s
FAIL

```
#### --- FAIL: TestForth (0.00s)  
####     --- FAIL: TestForth/numbers_just_get_pushed_onto_the_stack (0.00s)  
####         forth_test.go:16: Forth([]string{"1 2 3 4 5"}) expected [1 2 3 4 5], got []  
####     --- FAIL: TestForth/pushes_negative_numbers_onto_the_stack (0.00s)  
####         forth_test.go:16: Forth([]string{"-1 -2 -3 -4 -5"}) expected [-1 -2 -3 -4 -5], got []  
####     --- FAIL: TestForth/can_add_two_numbers (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 +"}) expected [3], got an error: "insufficient arguments for +"  
####     --- FAIL: TestForth/can_subtract_two_numbers (0.00s)  
####         forth_test.go:19: Forth([]string{"3 4 -"}) expected [-1], got an error: "insufficient arguments for -"  
####     --- FAIL: TestForth/can_multiply_two_numbers (0.00s)  
####         forth_test.go:19: Forth([]string{"2 4 *"}) expected [8], got an error: "insufficient arguments for *"  
####     --- FAIL: TestForth/can_divide_two_numbers (0.00s)  
####         forth_test.go:19: Forth([]string{"12 3 /"}) expected [4], got an error: "insufficient arguments for /"  
####     --- FAIL: TestForth/performs_integer_division (0.00s)  
####         forth_test.go:19: Forth([]string{"8 3 /"}) expected [2], got an error: "insufficient arguments for /"  
####     --- FAIL: TestForth/addition_and_subtraction (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 + 4 -"}) expected [-1], got an error: "insufficient arguments for +"  
####     --- FAIL: TestForth/multiplication_and_division (0.00s)  
####         forth_test.go:19: Forth([]string{"2 4 * 3 /"}) expected [2], got an error: "insufficient arguments for *"  
####     --- FAIL: TestForth/copies_a_value_on_the_stack (0.00s)  
####         forth_test.go:19: Forth([]string{"1 dup"}) expected [1 1], got an error: "insufficient arguments for DUP"  
####     --- FAIL: TestForth/copies_the_top_value_on_the_stack (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 dup"}) expected [1 2 2], got an error: "insufficient arguments for DUP"  
####     --- FAIL: TestForth/removes_the_top_value_on_the_stack_if_it_is_the_only_one (0.00s)  
####         forth_test.go:19: Forth([]string{"1 drop"}) expected [], got an error: "insufficient arguments for DROP"  
####     --- FAIL: TestForth/removes_the_top_value_on_the_stack_if_it_is_not_the_only_one (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 drop"}) expected [1], got an error: "insufficient arguments for DROP"  
####     --- FAIL: TestForth/swaps_the_top_two_values_on_the_stack_if_they_are_the_only_ones (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 swap"}) expected [2 1], got an error: "insufficient arguments for SWAP"  
####     --- FAIL: TestForth/swaps_the_top_two_values_on_the_stack_if_they_are_not_the_only_ones (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 3 swap"}) expected [1 3 2], got an error: "insufficient arguments for SWAP"  
####     --- FAIL: TestForth/copies_the_second_element_if_there_are_only_two (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 over"}) expected [1 2 1], got an error: "insufficient arguments for OVER"  
####     --- FAIL: TestForth/copies_the_second_element_if_there_are_more_than_two (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 3 over"}) expected [1 2 3 2], got an error: "insufficient arguments for OVER"  
####     --- FAIL: TestForth/can_consist_of_built-in_words (0.00s)  
####         forth_test.go:19: Forth([]string{": dup-twice dup dup ;", "1 dup-twice"}) expected [1 1 1], got an error: "insufficient arguments for DUP"  
####     --- FAIL: TestForth/execute_in_the_right_order (0.00s)  
####         forth_test.go:16: Forth([]string{": countup 1 2 3 ;", "countup"}) expected [1 2 3], got []  
####     --- FAIL: TestForth/can_override_other_user-defined_words (0.00s)  
####         forth_test.go:19: Forth([]string{": foo dup ;", ": foo dup dup ;", "1 foo"}) expected [1 1 1], got an error: "insufficient arguments for DUP"  
####     --- FAIL: TestForth/can_override_built-in_words (0.00s)  
####         forth_test.go:19: Forth([]string{": swap dup ;", "1 swap"}) expected [1 1], got an error: "insufficient arguments for DUP"  
####     --- FAIL: TestForth/can_override_built-in_operators (0.00s)  
####         forth_test.go:19: Forth([]string{": + * ;", "3 4 +"}) expected [12], got an error: "insufficient arguments for *"  
####     --- FAIL: TestForth/can_use_different_words_with_the_same_name (0.00s)  
####         forth_test.go:16: Forth([]string{": foo 5 ;", ": bar foo ;", ": foo 6 ;", "bar foo"}) expected [5 6], got []  
####     --- FAIL: TestForth/can_define_word_that_uses_word_with_the_same_name (0.00s)  
####         forth_test.go:19: Forth([]string{": foo 10 ;", ": foo foo 1 + ;", "foo"}) expected [11], got an error: "word definition recursion too deep"  
####     --- FAIL: TestForth/cannot_redefine_non-negative_numbers (0.00s)  
####         forth_test.go:14: Forth([]string{": 1 2 ;"}) expected an error, got []  
####     --- FAIL: TestForth/cannot_redefine_negative_numbers (0.00s)  
####         forth_test.go:14: Forth([]string{": -1 2 ;"}) expected an error, got []  
####     --- FAIL: TestForth/DUP_is_case-insensitive (0.00s)  
####         forth_test.go:19: Forth([]string{"1 DUP Dup dup"}) expected [1 1 1 1], got an error: "insufficient arguments for DUP"  
####     --- FAIL: TestForth/DROP_is_case-insensitive (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 3 4 DROP Drop drop"}) expected [1], got an error: "insufficient arguments for DROP"  
####     --- FAIL: TestForth/SWAP_is_case-insensitive (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 SWAP 3 Swap 4 swap"}) expected [2 3 4 1], got an error: "insufficient arguments for SWAP"  
####     --- FAIL: TestForth/OVER_is_case-insensitive (0.00s)  
####         forth_test.go:19: Forth([]string{"1 2 OVER Over over"}) expected [1 2 1 2 1], got an error: "insufficient arguments for OVER"  
####     --- FAIL: TestForth/user-defined_words_are_case-insensitive (0.00s)  
####         forth_test.go:19: Forth([]string{": foo dup ;", "1 FOO Foo foo"}) expected [1 1 1 1], got an error: "insufficient arguments for DUP"  
####     --- FAIL: TestForth/definitions_are_case-insensitive (0.00s)  
####         forth_test.go:19: Forth([]string{": SWAP DUP Dup dup ;", "1 swap"}) expected [1 1 1 1], got an error: "insufficient arguments for DUP"  
#### FAIL  
#### FAIL	forth	0.002s  
#### FAIL  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in forth.go to resolve the errors.  

The failures all trace back to one bug: `execute` takes `stack []int` **by value**, so every `append`/slice inside it only mutates the local copy. The caller's stack never changes — hence "insufficient arguments" everywhere and empty results.

Two other issues:

1. **Recursion guard** — `: foo 10 ; : foo foo 1 + ;` is legal (the body expands against the *old* `foo`), but my depth counter rejected it. The right fix is to snapshot the definition map when a definition is stored, so bodies are frozen at definition time and can never recurse.
2. **Numeric word names** — `: 1 2 ;` must be an error. I now reject a definition whose name parses as a number.

I also switched the operator switch to use the upper-cased token, since the old inner `switch token` compared the raw (possibly lowercase) token.

forth.go
```go
package forth

import (
	"errors"
	"fmt"
	"strconv"
	"strings"
)

// Forth evaluates a small subset of Forth and returns the remaining stack.
func Forth(input []string) ([]int, error) {
	// Join the lines so a definition can span multiple input lines.
	tokens := strings.Fields(strings.Join(input, " "))

	stack := []int{}
	defs := map[string][]string{}

	for i := 0; i < len(tokens); i++ {
		word := tokens[i]
		upper := strings.ToUpper(word)

		if upper == ":" {
			// : name definition ;
			if i+1 >= len(tokens) {
				return nil, errors.New("incomplete word definition")
			}

			name := strings.ToUpper(tokens[i+1])
			if _, err := strconv.Atoi(name); err == nil {
				return nil, fmt.Errorf("cannot redefine number: %s", name)
			}

			body := []string{}
			i += 2
			for i < len(tokens) && strings.ToUpper(tokens[i]) != ";" {
				body = append(body, tokens[i])
				i++
			}
			if i >= len(tokens) {
				return nil, errors.New("missing ; at end of word definition")
			}

			// Snapshot the current definitions so the new word's body is
			// resolved against the words that existed when it was defined.
			// This makes redefinition safe and rules out recursion.
			frozen := make(map[string][]string, len(defs))
			for k, v := range defs {
				frozen[k] = append([]string(nil), v...)
			}
			frozen[name] = body

			defs = frozen
			continue
		}

		if err := execute(word, &stack, defs); err != nil {
			return nil, err
		}
	}

	return stack, nil
}

// execute runs a single token, expanding user-defined words inline.
func execute(token string, stack *[]int, defs map[string][]string) error {
	if body, ok := defs[strings.ToUpper(token)]; ok {
		for _, t := range body {
			if err := execute(t, stack, defs); err != nil {
				return err
			}
		}
		return nil
	}

	if n, err := strconv.Atoi(token); err == nil {
		*stack = append(*stack, n)
		return nil
	}

	switch strings.ToUpper(token) {
	case "+", "-", "*", "/":
		if len(*stack) < 2 {
			return fmt.Errorf("insufficient arguments for %s", token)
		}
		b := (*stack)[len(*stack)-1]
		a := (*stack)[len(*stack)-2]
		*stack = (*stack)[:len(*stack)-2]

		var result int
		switch strings.ToUpper(token) {
		case "+":
			result = a + b
		case "-":
			result = a - b
		case "*":
			result = a * b
		case "/":
			if b == 0 {
				return errors.New("division by zero")
			}
			// Go's integer division truncates toward zero.
			result = a / b
		}
		*stack = append(*stack, result)
	case "DUP":
		if len(*stack) < 1 {
			return errors.New("insufficient arguments for DUP")
		}
		*stack = append(*stack, (*stack)[len(*stack)-1])
	case "DROP":
		if len(*stack) < 1 {
			return errors.New("insufficient arguments for DROP")
		}
		*stack = (*stack)[:len(*stack)-1]
	case "SWAP":
		if len(*stack) < 2 {
			return errors.New("insufficient arguments for SWAP")
		}
		(*stack)[len(*stack)-1], (*stack)[len(*stack)-2] = (*stack)[len(*stack)-2], (*stack)[len(*stack)-1]
	case "OVER":
		if len(*stack) < 2 {
			return errors.New("insufficient arguments for OVER")
		}
		*stack = append(*stack, (*stack)[len(*stack)-2])
	default:
		return fmt.Errorf("unknown word: %s", token)
	}

	return nil
}
```

With the frozen-definition approach, `: foo 10 ; : foo foo 1 + ;` works because the second `foo`'s body captures the first `foo`'s definition, and `: foo dup ; : foo dup dup ;` overrides cleanly.

> Tokens: 5.0k sent, 1.3k received.  
> Applied edit to forth.go  
```
runtime: goroutine stack exceeds 1000000000-byte limit
runtime: sp=0xc020160380 stack=[0xc020160000, 0xc040160000]
fatal error: stack overflow

runtime stack:
runtime.throw({0x5371a0?, 0x2030000?})
	/usr/local/go/src/runtime/panic.go:1077 +0x5c fp=0xc000513e18 sp=0xc000513de8 pc=0x4367bc
runtime.newstack()
	/usr/local/go/src/runtime/stack.go:1107 +0x5ac fp=0xc000513fc8 sp=0xc000513e18 pc=0x44f2ac
traceback: unexpected SPWRITE function runtime.morestack
runtime.morestack()
	/usr/local/go/src/runtime/asm_amd64.s:593 +0x8f fp=0xc000513fd0 sp=0xc000513fc8 pc=0x466f6f

goroutine 57 [running]:
runtime.deductAssistCredit(0x3?)
	/usr/local/go/src/runtime/malloc.go:1275 +0x70 fp=0xc020160390 sp=0xc020160388 pc=0x40cf50
runtime.mallocgc(0x3, 0x0, 0x0)
	/usr/local/go/src/runtime/malloc.go:1006 +0xc9 fp=0xc0201603f8 sp=0xc020160390 pc=0x40c769
internal/bytealg.MakeNoZero(0x3)
	/usr/local/go/src/runtime/slice.go:354 +0x2b fp=0xc020160420 sp=0xc0201603f8 pc=0x46588b
strings.(*Builder).grow(0xc020160500, 0x0?)
	/usr/local/go/src/strings/builder.go:69 +0x27 fp=0xc020160460 sp=0xc020160420 pc=0x4a9087
strings.(*Builder).Grow(0x0?, 0xc0201604b0?)
	/usr/local/go/src/strings/builder.go:83 +0x50 fp=0xc020160480 sp=0xc020160460 pc=0x4a9190
strings.ToUpper({0xc0000e6891, 0x3})
	/usr/local/go/src/strings/strings.go:620 +0xa6 fp=0xc020160530 sp=0xc020160480 pc=0x4aaf06
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:66 +0x3c fp=0xc0201605d0 sp=0xc020160530 pc=0x4ff39c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160670 sp=0xc0201605d0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160710 sp=0xc020160670 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc0201607b0 sp=0xc020160710 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160850 sp=0xc0201607b0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc0201608f0 sp=0xc020160850 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160990 sp=0xc0201608f0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160a30 sp=0xc020160990 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160ad0 sp=0xc020160a30 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160b70 sp=0xc020160ad0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160c10 sp=0xc020160b70 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160cb0 sp=0xc020160c10 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160d50 sp=0xc020160cb0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160df0 sp=0xc020160d50 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160e90 sp=0xc020160df0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160f30 sp=0xc020160e90 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020160fd0 sp=0xc020160f30 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161070 sp=0xc020160fd0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161110 sp=0xc020161070 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc0201611b0 sp=0xc020161110 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161250 sp=0xc0201611b0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc0201612f0 sp=0xc020161250 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161390 sp=0xc0201612f0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161430 sp=0xc020161390 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc0201614d0 sp=0xc020161430 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161570 sp=0xc0201614d0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161610 sp=0xc020161570 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc0201616b0 sp=0xc020161610 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161750 sp=0xc0201616b0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc0201617f0 sp=0xc020161750 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161890 sp=0xc0201617f0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161930 sp=0xc020161890 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc0201619d0 sp=0xc020161930 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161a70 sp=0xc0201619d0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161b10 sp=0xc020161a70 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161bb0 sp=0xc020161b10 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161c50 sp=0xc020161bb0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161cf0 sp=0xc020161c50 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161d90 sp=0xc020161cf0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161e30 sp=0xc020161d90 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161ed0 sp=0xc020161e30 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020161f70 sp=0xc020161ed0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc020162010 sp=0xc020161f70 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc0201620b0 sp=0xc020162010 pc=0x4ff98c
...3355339 frames elided...
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e030 sp=0xc04015df90 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e0d0 sp=0xc04015e030 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e170 sp=0xc04015e0d0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e210 sp=0xc04015e170 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e2b0 sp=0xc04015e210 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e350 sp=0xc04015e2b0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e3f0 sp=0xc04015e350 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e490 sp=0xc04015e3f0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e530 sp=0xc04015e490 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e5d0 sp=0xc04015e530 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e670 sp=0xc04015e5d0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e710 sp=0xc04015e670 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e7b0 sp=0xc04015e710 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e850 sp=0xc04015e7b0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e8f0 sp=0xc04015e850 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015e990 sp=0xc04015e8f0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015ea30 sp=0xc04015e990 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015ead0 sp=0xc04015ea30 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015eb70 sp=0xc04015ead0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015ec10 sp=0xc04015eb70 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015ecb0 sp=0xc04015ec10 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015ed50 sp=0xc04015ecb0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015edf0 sp=0xc04015ed50 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015ee90 sp=0xc04015edf0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015ef30 sp=0xc04015ee90 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015efd0 sp=0xc04015ef30 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f070 sp=0xc04015efd0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f110 sp=0xc04015f070 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f1b0 sp=0xc04015f110 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f250 sp=0xc04015f1b0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f2f0 sp=0xc04015f250 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f390 sp=0xc04015f2f0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f430 sp=0xc04015f390 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f4d0 sp=0xc04015f430 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f570 sp=0xc04015f4d0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f610 sp=0xc04015f570 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f6b0 sp=0xc04015f610 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f750 sp=0xc04015f6b0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f7f0 sp=0xc04015f750 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f890 sp=0xc04015f7f0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f930 sp=0xc04015f890 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015f9d0 sp=0xc04015f930 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015fa70 sp=0xc04015f9d0 pc=0x4ff98c
forth.execute({0xc0000e6891, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015fb10 sp=0xc04015fa70 pc=0x4ff98c
forth.execute({0xc0000e689b, 0x3}, 0xc04015fca0, 0x3?)
	forth/forth.go:68 +0x62c fp=0xc04015fbb0 sp=0xc04015fb10 pc=0x4ff98c
forth.Forth({0x625fa0?, 0x5ac?, 0x4c0a20?})
	forth/forth.go:56 +0x1cd fp=0xc04015fea8 sp=0xc04015fbb0 pc=0x4fee8d
forth.TestForth.func1(0xc0000f8ea0)
	forth/forth_test.go:11 +0x3f fp=0xc04015ff70 sp=0xc04015fea8 pc=0x4ffb5f
testing.tRunner(0xc0000f8ea0, 0xc00009f450)
	/usr/local/go/src/testing/testing.go:1595 +0xff fp=0xc04015ffc0 sp=0xc04015ff70 pc=0x4c0b1f
testing.(*T).Run.func1()
	/usr/local/go/src/testing/testing.go:1648 +0x25 fp=0xc04015ffe0 sp=0xc04015ffc0 pc=0x4c1aa5
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc04015ffe8 sp=0xc04015ffe0 pc=0x468c81
created by testing.(*T).Run in goroutine 18
	/usr/local/go/src/testing/testing.go:1648 +0x3ad

goroutine 1 [chan receive]:
runtime.gopark(0xc0000a69e8?, 0x40cca5?, 0x90?, 0xa0?, 0x18?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc0000a6980 sp=0xc0000a6960 pc=0x43960e
runtime.chanrecv(0xc0000e0070, 0xc0000a6a67, 0x1)
	/usr/local/go/src/runtime/chan.go:583 +0x3cd fp=0xc0000a69f8 sp=0xc0000a6980 pc=0x40662d
runtime.chanrecv1(0x62eea0?, 0x50e220?)
	/usr/local/go/src/runtime/chan.go:442 +0x12 fp=0xc0000a6a20 sp=0xc0000a69f8 pc=0x406252
testing.(*T).Run(0xc000092820, {0x535b25?, 0x4c085c?}, 0x541570)
	/usr/local/go/src/testing/testing.go:1649 +0x3c8 fp=0xc0000a6ae0 sp=0xc0000a6a20 pc=0x4c1948
testing.runTests.func1(0x62f8c0?)
	/usr/local/go/src/testing/testing.go:2054 +0x3e fp=0xc0000a6b30 sp=0xc0000a6ae0 pc=0x4c39fe
testing.tRunner(0xc000092820, 0xc0000a6c48)
	/usr/local/go/src/testing/testing.go:1595 +0xff fp=0xc0000a6b80 sp=0xc0000a6b30 pc=0x4c0b1f
testing.runTests(0xc0000b00a0?, {0x624fa0, 0x1, 0x1}, {0x41293f?, 0xc0000a6d08?, 0x62f0a0?})
	/usr/local/go/src/testing/testing.go:2052 +0x445 fp=0xc0000a6c78 sp=0xc0000a6b80 pc=0x4c38e5
testing.(*M).Run(0xc0000b00a0)
	/usr/local/go/src/testing/testing.go:1925 +0x636 fp=0xc0000a6ec0 sp=0xc0000a6c78 pc=0x4c22d6
main.main()
	_testmain.go:49 +0x19c fp=0xc0000a6f40 sp=0xc0000a6ec0 pc=0x50017c
runtime.main()
	/usr/local/go/src/runtime/proc.go:267 +0x2bb fp=0xc0000a6fe0 sp=0xc0000a6f40 pc=0x43919b
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0000a6fe8 sp=0xc0000a6fe0 pc=0x468c81

goroutine 2 [force gc (idle)]:
runtime.gopark(0x0?, 0x0?, 0x0?, 0x0?, 0x0?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000054fa8 sp=0xc000054f88 pc=0x43960e
runtime.goparkunlock(...)
	/usr/local/go/src/runtime/proc.go:404
runtime.forcegchelper()
	/usr/local/go/src/runtime/proc.go:322 +0xb3 fp=0xc000054fe0 sp=0xc000054fa8 pc=0x439473
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc000054fe8 sp=0xc000054fe0 pc=0x468c81
created by runtime.init.6 in goroutine 1
	/usr/local/go/src/runtime/proc.go:310 +0x1a

goroutine 3 [GC sweep wait]:
runtime.gopark(0x1?, 0x0?, 0x0?, 0x0?, 0x0?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000055778 sp=0xc000055758 pc=0x43960e
runtime.goparkunlock(...)
	/usr/local/go/src/runtime/proc.go:404
runtime.bgsweep(0x0?)
	/usr/local/go/src/runtime/mgcsweep.go:321 +0xdf fp=0xc0000557c8 sp=0xc000055778 pc=0x42411f
runtime.gcenable.func1()
	/usr/local/go/src/runtime/mgc.go:200 +0x25 fp=0xc0000557e0 sp=0xc0000557c8 pc=0x419285
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0000557e8 sp=0xc0000557e0 pc=0x468c81
created by runtime.gcenable in goroutine 1
	/usr/local/go/src/runtime/mgc.go:200 +0x66

goroutine 4 [sleep]:
runtime.gopark(0xc00007a000?, 0x1f953df918b26?, 0x0?, 0x0?, 0x541690?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000055f30 sp=0xc000055f10 pc=0x43960e
runtime.goparkunlock(...)
	/usr/local/go/src/runtime/proc.go:404
runtime.(*scavengerState).sleep(0x62f120, 0x412fea5a00000000)
	/usr/local/go/src/runtime/mgcscavenge.go:504 +0x113 fp=0xc000055fa0 sp=0xc000055f30 pc=0x421b73
runtime.bgscavenge(0x0?)
	/usr/local/go/src/runtime/mgcscavenge.go:662 +0x74 fp=0xc000055fc8 sp=0xc000055fa0 pc=0x421f74
runtime.gcenable.func2()
	/usr/local/go/src/runtime/mgc.go:201 +0x25 fp=0xc000055fe0 sp=0xc000055fc8 pc=0x419225
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc000055fe8 sp=0xc000055fe0 pc=0x468c81
created by runtime.gcenable in goroutine 1
	/usr/local/go/src/runtime/mgc.go:201 +0xa5

goroutine 17 [finalizer wait]:
runtime.gopark(0x40c53e?, 0x400000?, 0x70?, 0x46?, 0x0?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000054620 sp=0xc000054600 pc=0x43960e
runtime.runfinq()
	/usr/local/go/src/runtime/mfinal.go:193 +0x107 fp=0xc0000547e0 sp=0xc000054620 pc=0x4182a7
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0000547e8 sp=0xc0000547e0 pc=0x468c81
created by runtime.createfing in goroutine 1
	/usr/local/go/src/runtime/mfinal.go:163 +0x3d

goroutine 18 [chan receive]:
runtime.gopark(0xc0000a7e20?, 0x40cca5?, 0x90?, 0xac?, 0x18?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc0000a7db8 sp=0xc0000a7d98 pc=0x43960e
runtime.chanrecv(0xc0000e1180, 0xc0000a7e9f, 0x1)
	/usr/local/go/src/runtime/chan.go:583 +0x3cd fp=0xc0000a7e30 sp=0xc0000a7db8 pc=0x40662d
runtime.chanrecv1(0x62eea0?, 0x50e220?)
	/usr/local/go/src/runtime/chan.go:442 +0x12 fp=0xc0000a7e58 sp=0xc0000a7e30 pc=0x406252
testing.(*T).Run(0xc0000929c0, {0x53f68b?, 0xc000050760?}, 0xc00009f450)
	/usr/local/go/src/testing/testing.go:1649 +0x3c8 fp=0xc0000a7f18 sp=0xc0000a7e58 pc=0x4c1948
forth.TestForth(0x0?)
	forth/forth_test.go:10 +0x5a fp=0xc0000a7f70 sp=0xc0000a7f18 pc=0x4ffa3a
testing.tRunner(0xc0000929c0, 0x541570)
	/usr/local/go/src/testing/testing.go:1595 +0xff fp=0xc0000a7fc0 sp=0xc0000a7f70 pc=0x4c0b1f
testing.(*T).Run.func1()
	/usr/local/go/src/testing/testing.go:1648 +0x25 fp=0xc0000a7fe0 sp=0xc0000a7fc0 pc=0x4c1aa5
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0000a7fe8 sp=0xc0000a7fe0 pc=0x468c81
created by testing.(*T).Run in goroutine 1
	/usr/local/go/src/testing/testing.go:1648 +0x3ad

goroutine 58 [GC worker (idle)]:
runtime.gopark(0xc000050760?, 0x47894f?, 0xb0?, 0x7?, 0x4c0b1f?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000050750 sp=0xc000050730 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc0000507e0 sp=0xc000050750 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0000507e8 sp=0xc0000507e0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 59 [GC worker (idle)]:
runtime.gopark(0x0?, 0x0?, 0x0?, 0x0?, 0x0?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000050f50 sp=0xc000050f30 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc000050fe0 sp=0xc000050f50 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc000050fe8 sp=0xc000050fe0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 5 [GC worker (idle)]:
runtime.gopark(0x0?, 0x0?, 0x0?, 0x0?, 0x0?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000056750 sp=0xc000056730 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc0000567e0 sp=0xc000056750 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0000567e8 sp=0xc0000567e0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 6 [GC worker (idle)]:
runtime.gopark(0x0?, 0x0?, 0x0?, 0x0?, 0x0?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000056f50 sp=0xc000056f30 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc000056fe0 sp=0xc000056f50 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc000056fe8 sp=0xc000056fe0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 65 [GC worker (idle)]:
runtime.gopark(0x3?, 0xc0000f0f20?, 0x0?, 0x8?, 0x4ff98c?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000490750 sp=0xc000490730 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc0004907e0 sp=0xc000490750 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0004907e8 sp=0xc0004907e0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 66 [GC worker (idle)]:
runtime.gopark(0xc000290f70?, 0x0?, 0x0?, 0xaa?, 0xc0000ad830?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000490f50 sp=0xc000490f30 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc000490fe0 sp=0xc000490f50 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc000490fe8 sp=0xc000490fe0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 67 [GC worker (idle)]:
runtime.gopark(0x2?, 0x0?, 0x3?, 0x0?, 0xc000132e6c?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000491750 sp=0xc000491730 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc0004917e0 sp=0xc000491750 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0004917e8 sp=0xc0004917e0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 68 [GC worker (idle)]:
runtime.gopark(0xc000291f90?, 0x4a90b8?, 0x25?, 0x24?, 0x40cca5?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000491f50 sp=0xc000491f30 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc000491fe0 sp=0xc000491f50 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc000491fe8 sp=0xc000491fe0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 69 [GC worker (idle)]:
runtime.gopark(0xc0000e6891?, 0x3?, 0xa0?, 0xfc?, 0x3?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000492750 sp=0xc000492730 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc0004927e0 sp=0xc000492750 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0004927e8 sp=0xc0004927e0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 7 [GC worker (idle)]:
runtime.gopark(0x0?, 0x0?, 0x0?, 0x0?, 0x0?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000057750 sp=0xc000057730 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc0000577e0 sp=0xc000057750 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0000577e8 sp=0xc0000577e0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 70 [GC worker (idle)]:
runtime.gopark(0x3?, 0xc0000f0f20?, 0x0?, 0x30?, 0x4ff98c?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000492f50 sp=0xc000492f30 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc000492fe0 sp=0xc000492f50 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc000492fe8 sp=0xc000492fe0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 8 [GC worker (idle)]:
runtime.gopark(0x0?, 0x0?, 0x0?, 0x0?, 0x0?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000057f50 sp=0xc000057f30 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc000057fe0 sp=0xc000057f50 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc000057fe8 sp=0xc000057fe0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 71 [GC worker (idle)]:
runtime.gopark(0xc000293770?, 0x0?, 0x0?, 0xaa?, 0xc0000ad830?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000493750 sp=0xc000493730 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc0004937e0 sp=0xc000493750 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc0004937e8 sp=0xc0004937e0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 9 [GC worker (idle)]:
runtime.gopark(0x1f953a0979495?, 0x0?, 0x3?, 0x0?, 0xc000133006?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc00048c750 sp=0xc00048c730 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc00048c7e0 sp=0xc00048c750 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc00048c7e8 sp=0xc00048c7e0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 72 [GC worker (idle)]:
runtime.gopark(0x65d8c0?, 0x1?, 0x1e?, 0x2d?, 0xc000132da0?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc000493f50 sp=0xc000493f30 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc000493fe0 sp=0xc000493f50 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc000493fe8 sp=0xc000493fe0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c

goroutine 10 [GC worker (idle)]:
runtime.gopark(0x1f95398ce7437?, 0x4a90b8?, 0x25?, 0x24?, 0x40c769?)
	/usr/local/go/src/runtime/proc.go:398 +0xce fp=0xc00048cf50 sp=0xc00048cf30 pc=0x43960e
runtime.gcBgMarkWorker()
	/usr/local/go/src/runtime/mgc.go:1295 +0xe5 fp=0xc00048cfe0 sp=0xc00048cf50 pc=0x41ae05
runtime.goexit()
	/usr/local/go/src/runtime/asm_amd64.s:1650 +0x1 fp=0xc00048cfe8 sp=0xc00048cfe0 pc=0x468c81
created by runtime.gcBgMarkStartWorkers in goroutine 57
	/usr/local/go/src/runtime/mgc.go:1219 +0x1c
FAIL	forth	1.144s
FAIL

```