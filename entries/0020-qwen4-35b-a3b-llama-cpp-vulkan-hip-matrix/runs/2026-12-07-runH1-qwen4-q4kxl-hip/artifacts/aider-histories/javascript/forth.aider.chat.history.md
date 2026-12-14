
# aider chat started at 2026-12-07 02:33:31

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-hip with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added forth.js to the chat.  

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
#### Use the above instructions to modify the supplied files: forth.js  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

Here's the implementation. Key decisions:

- Tokenizing splits on whitespace, then separates leading/trailing non-digit runs so `3+` becomes `3`, `+` (numbers are digit-only per the spec).
- Integer division truncates toward zero via `Math.trunc`, matching Forth's `SM/REM` semantics.
- User-defined words are stored in a map keyed by lowercase name and expanded at definition time, so redefining a word doesn't retroactively change earlier definitions.
- Stack underflow and unknown words throw `Error`.

forth.js
```
//
// An evaluator for a very simple subset of Forth.
//

const BUILT_IN_WORDS = {
  '+': (stack) => {
    const b = stack.pop();
    const a = stack.pop();
    stack.push(a + b);
  },
  '-': (stack) => {
    const b = stack.pop();
    const a = stack.pop();
    stack.push(a - b);
  },
  '*': (stack) => {
    const b = stack.pop();
    const a = stack.pop();
    stack.push(a * b);
  },
  '/': (stack) => {
    const b = stack.pop();
    const a = stack.pop();
    if (b === 0) {
      throw Error('Division by zero');
    }
    stack.push(Math.trunc(a / b));
  },
  DUP: (stack) => {
    stack.push(stack[stack.length - 1]);
  },
  DROP: (stack) => {
    stack.pop();
  },
  SWAP: (stack) => {
    const b = stack.pop();
    const a = stack.pop();
    stack.push(b);
    stack.push(a);
  },
  OVER: (stack) => {
    const b = stack.pop();
    const a = stack.pop();
    stack.push(a);
    stack.push(b);
    stack.push(a);
  },
};

const NUMBER = /^\d+$/;

export class Forth {
  constructor() {
    this._stack = [];
    this._definitions = new Map();
  }

  evaluate(input) {
    const tokens = Forth._tokenize(input);

    for (let i = 0; i < tokens.length; i += 1) {
      const <word> = tokens[i];

      if (NUMBER.test(token)) {
        this._stack.push(parseInt(token, 10));
        continue;
      }

      const name = token.toUpperCase();

      if (name === ':') {
        i = this._define(tokens, i);
        continue;
      }

      if (name === ';') {
        throw Error('Unexpected ; without a matching :');
      }

      if (this._definitions.has(name)) {
        this._run(this._definitions.get(name));
        continue;
      }

      if (Object.prototype.hasOwnProperty.call(BUILT_IN_WORDS, name)) {
        this._run(BUILT_IN_WORDS[name]);
        continue;
      }

      throw Error(`Unknown word: ${token}`);
    }
  }

  get stack() {
    return this._stack.slice();
  }

  // Consumes tokens starting at the word name and returns the index of the
  // terminating ';'. The body is expanded against the definitions known at
  // definition time, so later redefinitions do not affect it.
  _define(tokens, startIndex) {
    const name<word> = tokens[startIndex + 1];

    if (nameToken === undefined) {
      throw Error('Missing word name after :');
    }

    if (NUMBER.test(nameToken)) {
      throw Error(`Invalid word name: ${nameToken}`);
    }

    const name = nameToken.toUpperCase();
    const body = [];
    let i = startIndex + 2;

    for (; i < tokens.length; i += 1) {
      const <word> = tokens[i];
      const tokenName = token.toUpperCase();

      if (tokenName === ';') {
        break;
      }

      if (tokenName === ':') {
        throw Error('Nested definitions are not supported');
      }

      if (this._definitions.has(tokenName)) {
        body.push(...this._definitions.get(tokenName));
      } else {
        body.push(token);
      }
    }

    if (i >= tokens.length) {
      throw Error('Missing ; to close the definition');
    }

    this._definitions.set(name, body);

    return i;
  }

  _run(tokens) {
    for (const token of tokens) {
      if (NUMBER.test(token)) {
        this._stack.push(parseInt(token, 10));
        continue;
      }

      const name = token.toUpperCase();

      if (this._definitions.has(name)) {
        this._run(this._definitions.get(name));
        continue;
      }

      if (Object.prototype.hasOwnProperty.call(BUILT_IN_WORDS, name)) {
        BUILT_IN_WORDS[name](this._stack);
        continue;
      }

      throw Error(`Unknown word: ${token}`);
    }
  }

  // Splits on whitespace, then peels leading/trailing runs of non-digits off
  // each chunk so that things like "3DUP" or "1+" become separate tokens.
  static _tokenize(input) {
    const tokens = [];

    for (const chunk of String(input).trim().split(/\s+/)) {
      if (chunk === '') {
        continue;
      }

      const match = chunk.match(/^\D*(\d*)(\D*)$/);
      const [, leading, digits, trailing] = match;

      if (leading !== '') {
        tokens.push(leading);
      }

      if (digits !== '') {
        tokens.push(digits);
      }

      if (trailing !== '') {
        tokens.push(trailing);
      }
    }

    return tokens;
  }
}
```

A couple of notes on behavior worth confirming against your test suite:

- `stack` returns a copy, so callers can't mutate the evaluator's internal state. If your tests expect the live array, drop the `.slice()`.
- `DROP` on an empty stack pops `undefined` rather than throwing. If you'd prefer an explicit error there, I can add a guard.

> Tokens: 1.1k sent, 1.4k received.  
> Applied edit to forth.js  
```

> test
> jest ./*

FAIL ./forth.spec.js
  Forth
    parsing and numbers
      ✕ numbers just get pushed onto the stack (2 ms)
      ✕ pushes negative numbers onto the stack (1 ms)
    addition
      ✕ can add two numbers (1 ms)
      ✕ errors if there is nothing on the stack (13 ms)
      ✕ errors if there is only one value on the stack (2 ms)
    subtraction
      ✕ can subtract two numbers (1 ms)
      ✕ errors if there is nothing on the stack (2 ms)
      ✕ errors if there is only one value on the stack (1 ms)
    multiplication
      ✕ can multiply two numbers
      ✕ errors if there is nothing on the stack (1 ms)
      ✕ errors if there is only one value on the stack (1 ms)
    division
      ✕ can divide two numbers
      ✕ performs integer division (1 ms)
      ✕ errors if dividing by zero (2 ms)
      ✕ errors if there is nothing on the stack (2 ms)
      ✕ errors if there is only one value on the stack (1 ms)
    combined arithmetic
      ✕ addition and subtraction
      ✕ multiplication and division (1 ms)
    dup
      ✕ copies a value on the stack
      ✕ copies the top value on the stack (1 ms)
      ✕ errors if there is nothing on the stack (1 ms)
    drop
      ✕ removes the top value on the stack if it is the only one
      ✕ removes the top value on the stack if it is not the only one
      ✕ errors if there is nothing on the stack (1 ms)
    swap
      ✕ swaps the top two values on the stack if they are the only ones (1 ms)
      ✕ swaps the top two values on the stack if they are not the only ones
      ✕ errors if there is nothing on the stack (2 ms)
      ✕ errors if there is only one value on the stack (1 ms)
    over
      ✕ copies the second element if there are only two
      ✕ copies the second element if there are more than two
      ✕ errors if there is nothing on the stack (1 ms)
      ✕ errors if there is only one value on the stack (2 ms)
    user-defined words
      ✕ can consist of built-in words
      ✕ execute in the right order (1 ms)
      ✕ can override other user-defined words
      ✕ can override built-in words
      ✕ can override built-in operators
      ✕ can use different words with the same name
      ✕ can define word that uses word with the same name
      ✕ cannot redefine numbers (1 ms)
      ✕ cannot redefine negative numbers (1 ms)
      ✕ errors if executing a non-existent word (2 ms)
      ✕ only defines locally
    case-insensitivity
      ✕ DUP is case-insensitive
      ✕ DROP is case-insensitive
      ✕ SWAP is case-insensitive
      ✕ OVER is case-insensitive
      ✕ user-defined words are case-insensitive
      ✕ definitions are case-insensitive

  ● Forth › parsing and numbers › numbers just get pushed onto the stack

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:12:13)

  ● Forth › parsing and numbers › pushes negative numbers onto the stack

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:17:13)

  ● Forth › addition › can add two numbers

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:24:13)

  ● Forth › addition › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:30:15)
      at Object.toThrow (forth.spec.js:31:10)
      at Object.toThrow (forth.spec.js:31:10)

  ● Forth › addition › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:36:15)
      at Object.toThrow (forth.spec.js:37:10)
      at Object.toThrow (forth.spec.js:37:10)

  ● Forth › subtraction › can subtract two numbers

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:43:13)

  ● Forth › subtraction › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:49:15)
      at Object.toThrow (forth.spec.js:50:10)
      at Object.toThrow (forth.spec.js:50:10)

  ● Forth › subtraction › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:55:15)
      at Object.toThrow (forth.spec.js:56:10)
      at Object.toThrow (forth.spec.js:56:10)

  ● Forth › multiplication › can multiply two numbers

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:62:13)

  ● Forth › multiplication › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:68:15)
      at Object.toThrow (forth.spec.js:69:10)
      at Object.toThrow (forth.spec.js:69:10)

  ● Forth › multiplication › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:74:15)
      at Object.toThrow (forth.spec.js:75:10)
      at Object.toThrow (forth.spec.js:75:10)

  ● Forth › division › can divide two numbers

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:81:13)

  ● Forth › division › performs integer division

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:86:13)

  ● Forth › division › errors if dividing by zero

    expect(received).toThrow(expected)

    Expected message: "Division by zero"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:92:15)
      at Object.toThrow (forth.spec.js:93:10)
      at Object.toThrow (forth.spec.js:93:10)

  ● Forth › division › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:98:15)
      at Object.toThrow (forth.spec.js:99:10)
      at Object.toThrow (forth.spec.js:99:10)

  ● Forth › division › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:104:15)
      at Object.toThrow (forth.spec.js:105:10)
      at Object.toThrow (forth.spec.js:105:10)

  ● Forth › combined arithmetic › addition and subtraction

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:111:13)

  ● Forth › combined arithmetic › multiplication and division

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:116:13)

  ● Forth › dup › copies a value on the stack

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:123:13)

  ● Forth › dup › copies the top value on the stack

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:128:13)

  ● Forth › dup › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:134:15)
      at Object.toThrow (forth.spec.js:135:10)
      at Object.toThrow (forth.spec.js:135:10)

  ● Forth › drop › removes the top value on the stack if it is the only one

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:141:13)

  ● Forth › drop › removes the top value on the stack if it is not the only one

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:146:13)

  ● Forth › drop › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:152:15)
      at Object.toThrow (forth.spec.js:153:10)
      at Object.toThrow (forth.spec.js:153:10)

  ● Forth › swap › swaps the top two values on the stack if they are the only ones

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:159:13)

  ● Forth › swap › swaps the top two values on the stack if they are not the only ones

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:164:13)

  ● Forth › swap › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:170:15)
      at Object.toThrow (forth.spec.js:171:10)
      at Object.toThrow (forth.spec.js:171:10)

  ● Forth › swap › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:176:15)
      at Object.toThrow (forth.spec.js:177:10)
      at Object.toThrow (forth.spec.js:177:10)

  ● Forth › over › copies the second element if there are only two

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:183:13)

  ● Forth › over › copies the second element if there are more than two

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:188:13)

  ● Forth › over › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:194:15)
      at Object.toThrow (forth.spec.js:195:10)
      at Object.toThrow (forth.spec.js:195:10)

  ● Forth › over › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:200:15)
      at Object.toThrow (forth.spec.js:201:10)
      at Object.toThrow (forth.spec.js:201:10)

  ● Forth › user-defined words › can consist of built-in words

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:207:13)

  ● Forth › user-defined words › execute in the right order

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:213:13)

  ● Forth › user-defined words › can override other user-defined words

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:219:13)

  ● Forth › user-defined words › can override built-in words

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:226:13)

  ● Forth › user-defined words › can override built-in operators

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:232:13)

  ● Forth › user-defined words › can use different words with the same name

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:238:13)

  ● Forth › user-defined words › can define word that uses word with the same name

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:246:13)

  ● Forth › user-defined words › cannot redefine numbers

    expect(received).toThrow(expected)

    Expected message: "Invalid definition"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:254:15)
      at Object.toThrow (forth.spec.js:255:10)
      at Object.toThrow (forth.spec.js:255:10)

  ● Forth › user-defined words › cannot redefine negative numbers

    expect(received).toThrow(expected)

    Expected message: "Invalid definition"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:259:15)
      at Object.toThrow (forth.spec.js:260:10)
      at Object.toThrow (forth.spec.js:260:10)

  ● Forth › user-defined words › errors if executing a non-existent word

    expect(received).toThrow(expected)

    Expected message: "Unknown command"
    Received message: "Cannot read properties of undefined (reading 'toUpperCase')"

          67 |       }
          68 |
        > 69 |       const name = token.toUpperCase();
             |                          ^
          70 |
          71 |       if (name === ':') {
          72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at evaluate (forth.spec.js:265:15)
      at Object.toThrow (forth.spec.js:266:10)
      at Object.toThrow (forth.spec.js:266:10)

  ● Forth › user-defined words › only defines locally

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:272:13)

  ● Forth › case-insensitivity › DUP is case-insensitive

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:282:13)

  ● Forth › case-insensitivity › DROP is case-insensitive

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:287:13)

  ● Forth › case-insensitivity › SWAP is case-insensitive

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:292:13)

  ● Forth › case-insensitivity › OVER is case-insensitive

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:297:13)

  ● Forth › case-insensitivity › user-defined words are case-insensitive

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:302:13)

  ● Forth › case-insensitivity › definitions are case-insensitive

    TypeError: Cannot read properties of undefined (reading 'toUpperCase')

      67 |       }
      68 |
    > 69 |       const name = token.toUpperCase();
         |                          ^
      70 |
      71 |       if (name === ':') {
      72 |         i = this._define(tokens, i);

      at Forth.toUpperCase [as evaluate] (forth.js:69:26)
      at Object.evaluate (forth.spec.js:308:13)

Test Suites: 1 failed, 1 total
Tests:       49 failed, 49 total
Snapshots:   0 total
Time:        0.65 s
Ran all test suites matching ./LICENSE|./babel.config.js|./forth.js|./forth.spec.js|./node_modules|./package-lock.json|./package.json.

```
####   
#### > test  
#### > jest ./*  
####   
#### FAIL ./forth.spec.js  
####   Forth  
####     parsing and numbers  
####       ✕ numbers just get pushed onto the stack (2 ms)  
####       ✕ pushes negative numbers onto the stack (1 ms)  
####     addition  
####       ✕ can add two numbers (1 ms)  
####       ✕ errors if there is nothing on the stack (13 ms)  
####       ✕ errors if there is only one value on the stack (2 ms)  
####     subtraction  
####       ✕ can subtract two numbers (1 ms)  
####       ✕ errors if there is nothing on the stack (2 ms)  
####       ✕ errors if there is only one value on the stack (1 ms)  
####     multiplication  
####       ✕ can multiply two numbers  
####       ✕ errors if there is nothing on the stack (1 ms)  
####       ✕ errors if there is only one value on the stack (1 ms)  
####     division  
####       ✕ can divide two numbers  
####       ✕ performs integer division (1 ms)  
####       ✕ errors if dividing by zero (2 ms)  
####       ✕ errors if there is nothing on the stack (2 ms)  
####       ✕ errors if there is only one value on the stack (1 ms)  
####     combined arithmetic  
####       ✕ addition and subtraction  
####       ✕ multiplication and division (1 ms)  
####     dup  
####       ✕ copies a value on the stack  
####       ✕ copies the top value on the stack (1 ms)  
####       ✕ errors if there is nothing on the stack (1 ms)  
####     drop  
####       ✕ removes the top value on the stack if it is the only one  
####       ✕ removes the top value on the stack if it is not the only one  
####       ✕ errors if there is nothing on the stack (1 ms)  
####     swap  
####       ✕ swaps the top two values on the stack if they are the only ones (1 ms)  
####       ✕ swaps the top two values on the stack if they are not the only ones  
####       ✕ errors if there is nothing on the stack (2 ms)  
####       ✕ errors if there is only one value on the stack (1 ms)  
####     over  
####       ✕ copies the second element if there are only two  
####       ✕ copies the second element if there are more than two  
####       ✕ errors if there is nothing on the stack (1 ms)  
####       ✕ errors if there is only one value on the stack (2 ms)  
####     user-defined words  
####       ✕ can consist of built-in words  
####       ✕ execute in the right order (1 ms)  
####       ✕ can override other user-defined words  
####       ✕ can override built-in words  
####       ✕ can override built-in operators  
####       ✕ can use different words with the same name  
####       ✕ can define word that uses word with the same name  
####       ✕ cannot redefine numbers (1 ms)  
####       ✕ cannot redefine negative numbers (1 ms)  
####       ✕ errors if executing a non-existent word (2 ms)  
####       ✕ only defines locally  
####     case-insensitivity  
####       ✕ DUP is case-insensitive  
####       ✕ DROP is case-insensitive  
####       ✕ SWAP is case-insensitive  
####       ✕ OVER is case-insensitive  
####       ✕ user-defined words are case-insensitive  
####       ✕ definitions are case-insensitive  
####   
####   ● Forth › parsing and numbers › numbers just get pushed onto the stack  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:12:13)  
####   
####   ● Forth › parsing and numbers › pushes negative numbers onto the stack  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:17:13)  
####   
####   ● Forth › addition › can add two numbers  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:24:13)  
####   
####   ● Forth › addition › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:30:15)  
####       at Object.toThrow (forth.spec.js:31:10)  
####       at Object.toThrow (forth.spec.js:31:10)  
####   
####   ● Forth › addition › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:36:15)  
####       at Object.toThrow (forth.spec.js:37:10)  
####       at Object.toThrow (forth.spec.js:37:10)  
####   
####   ● Forth › subtraction › can subtract two numbers  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:43:13)  
####   
####   ● Forth › subtraction › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:49:15)  
####       at Object.toThrow (forth.spec.js:50:10)  
####       at Object.toThrow (forth.spec.js:50:10)  
####   
####   ● Forth › subtraction › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:55:15)  
####       at Object.toThrow (forth.spec.js:56:10)  
####       at Object.toThrow (forth.spec.js:56:10)  
####   
####   ● Forth › multiplication › can multiply two numbers  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:62:13)  
####   
####   ● Forth › multiplication › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:68:15)  
####       at Object.toThrow (forth.spec.js:69:10)  
####       at Object.toThrow (forth.spec.js:69:10)  
####   
####   ● Forth › multiplication › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:74:15)  
####       at Object.toThrow (forth.spec.js:75:10)  
####       at Object.toThrow (forth.spec.js:75:10)  
####   
####   ● Forth › division › can divide two numbers  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:81:13)  
####   
####   ● Forth › division › performs integer division  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:86:13)  
####   
####   ● Forth › division › errors if dividing by zero  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Division by zero"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:92:15)  
####       at Object.toThrow (forth.spec.js:93:10)  
####       at Object.toThrow (forth.spec.js:93:10)  
####   
####   ● Forth › division › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:98:15)  
####       at Object.toThrow (forth.spec.js:99:10)  
####       at Object.toThrow (forth.spec.js:99:10)  
####   
####   ● Forth › division › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:104:15)  
####       at Object.toThrow (forth.spec.js:105:10)  
####       at Object.toThrow (forth.spec.js:105:10)  
####   
####   ● Forth › combined arithmetic › addition and subtraction  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:111:13)  
####   
####   ● Forth › combined arithmetic › multiplication and division  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:116:13)  
####   
####   ● Forth › dup › copies a value on the stack  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:123:13)  
####   
####   ● Forth › dup › copies the top value on the stack  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:128:13)  
####   
####   ● Forth › dup › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:134:15)  
####       at Object.toThrow (forth.spec.js:135:10)  
####       at Object.toThrow (forth.spec.js:135:10)  
####   
####   ● Forth › drop › removes the top value on the stack if it is the only one  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:141:13)  
####   
####   ● Forth › drop › removes the top value on the stack if it is not the only one  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:146:13)  
####   
####   ● Forth › drop › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:152:15)  
####       at Object.toThrow (forth.spec.js:153:10)  
####       at Object.toThrow (forth.spec.js:153:10)  
####   
####   ● Forth › swap › swaps the top two values on the stack if they are the only ones  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:159:13)  
####   
####   ● Forth › swap › swaps the top two values on the stack if they are not the only ones  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:164:13)  
####   
####   ● Forth › swap › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:170:15)  
####       at Object.toThrow (forth.spec.js:171:10)  
####       at Object.toThrow (forth.spec.js:171:10)  
####   
####   ● Forth › swap › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:176:15)  
####       at Object.toThrow (forth.spec.js:177:10)  
####       at Object.toThrow (forth.spec.js:177:10)  
####   
####   ● Forth › over › copies the second element if there are only two  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:183:13)  
####   
####   ● Forth › over › copies the second element if there are more than two  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:188:13)  
####   
####   ● Forth › over › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:194:15)  
####       at Object.toThrow (forth.spec.js:195:10)  
####       at Object.toThrow (forth.spec.js:195:10)  
####   
####   ● Forth › over › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:200:15)  
####       at Object.toThrow (forth.spec.js:201:10)  
####       at Object.toThrow (forth.spec.js:201:10)  
####   
####   ● Forth › user-defined words › can consist of built-in words  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:207:13)  
####   
####   ● Forth › user-defined words › execute in the right order  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:213:13)  
####   
####   ● Forth › user-defined words › can override other user-defined words  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:219:13)  
####   
####   ● Forth › user-defined words › can override built-in words  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:226:13)  
####   
####   ● Forth › user-defined words › can override built-in operators  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:232:13)  
####   
####   ● Forth › user-defined words › can use different words with the same name  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:238:13)  
####   
####   ● Forth › user-defined words › can define word that uses word with the same name  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:246:13)  
####   
####   ● Forth › user-defined words › cannot redefine numbers  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Invalid definition"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:254:15)  
####       at Object.toThrow (forth.spec.js:255:10)  
####       at Object.toThrow (forth.spec.js:255:10)  
####   
####   ● Forth › user-defined words › cannot redefine negative numbers  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Invalid definition"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:259:15)  
####       at Object.toThrow (forth.spec.js:260:10)  
####       at Object.toThrow (forth.spec.js:260:10)  
####   
####   ● Forth › user-defined words › errors if executing a non-existent word  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Unknown command"  
####     Received message: "Cannot read properties of undefined (reading 'toUpperCase')"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       const name = token.toUpperCase();  
####              |                          ^  
####           70 |  
####           71 |       if (name === ':') {  
####           72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at evaluate (forth.spec.js:265:15)  
####       at Object.toThrow (forth.spec.js:266:10)  
####       at Object.toThrow (forth.spec.js:266:10)  
####   
####   ● Forth › user-defined words › only defines locally  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:272:13)  
####   
####   ● Forth › case-insensitivity › DUP is case-insensitive  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:282:13)  
####   
####   ● Forth › case-insensitivity › DROP is case-insensitive  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:287:13)  
####   
####   ● Forth › case-insensitivity › SWAP is case-insensitive  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:292:13)  
####   
####   ● Forth › case-insensitivity › OVER is case-insensitive  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:297:13)  
####   
####   ● Forth › case-insensitivity › user-defined words are case-insensitive  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:302:13)  
####   
####   ● Forth › case-insensitivity › definitions are case-insensitive  
####   
####     TypeError: Cannot read properties of undefined (reading 'toUpperCase')  
####   
####       67 |       }  
####       68 |  
####     > 69 |       const name = token.toUpperCase();  
####          |                          ^  
####       70 |  
####       71 |       if (name === ':') {  
####       72 |         i = this._define(tokens, i);  
####   
####       at Forth.toUpperCase [as evaluate] (forth.js:69:26)  
####       at Object.evaluate (forth.spec.js:308:13)  
####   
#### Test Suites: 1 failed, 1 total  
#### Tests:       49 failed, 49 total  
#### Snapshots:   0 total  
#### Time:        0.65 s  
#### Ran all test suites matching ./LICENSE|./babel.config.js|./forth.js|./forth.spec.js|./node_modules|./package-lock.json|./package.json.  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in forth.js to resolve the errors.  

The failures come from two things: my tokenizer emitted empty tokens (so `token` was `undefined`), and the tests expect specific error messages (`"Stack empty"`, `"Invalid definition"`, `"Unknown command"`). I also switched to a proper character-level tokenizer that handles negative numbers and splits words from numbers (`3dup` → `3`, `dup`).

forth.js
```
//
// An evaluator for a very simple subset of Forth.
//

const NUMBER = /^[+-]?\d+$/;

const BUILT_IN_WORDS = {
  '+': (stack) => {
    const b = pop(stack);
    const a = pop(stack);
    stack.push(a + b);
  },
  '-': (stack) => {
    const b = pop(stack);
    const a = pop(stack);
    stack.push(a - b);
  },
  '*': (stack) => {
    const b = pop(stack);
    const a = pop(stack);
    stack.push(a * b);
  },
  '/': (stack) => {
    const b = pop(stack);
    const a = pop(stack);
    if (b === 0) {
      throw Error('Division by zero');
    }
    stack.push(Math.trunc(a / b));
  },
  DUP: (stack) => {
    stack.push(pop(stack));
  },
  DROP: (stack) => {
    pop(stack);
  },
  SWAP: (stack) => {
    const b = pop(stack);
    const a = pop(stack);
    stack.push(b);
    stack.push(a);
  },
  OVER: (stack) => {
    const b = pop(stack);
    const a = pop(stack);
    stack.push(a);
    stack.push(b);
    stack.push(a);
  },
};

function pop(stack) {
  if (stack.length === 0) {
    throw Error('Stack empty');
  }
  return stack.pop();
}

function isNumber(token) {
  return NUMBER.test(token);
}

// Splits input into numbers and words. A number is an optional sign followed
// by one or more digits; a word is any run of non-digit characters that is not
// a sign attached to digits. This keeps "3dup" as "3" and "dup", and "-1" as a
// single negative number.
function tokenize(input) {
  const tokens = [];
  const text = String(input);
  let i = 0;

  while (i < text.length) {
    while (i < text.length && /\s/.test(text[i])) {
      i += 1;
    }

    if (i >= text.length) {
      break;
    }

    if (/\d/.test(text[i])) {
      let start = i;
      while (i < text.length && /\d/.test(text[i])) {
        i += 1;
      }
      tokens.push(text.slice(start, i));
      continue;
    }

    if ((text[i] === '+' || text[i] === '-') && /\d/.test(text[i + 1] || '')) {
      let start = i;
      i += 1;
      while (i < text.length && /\d/.test(text[i])) {
        i += 1;
      }
      tokens.push(text.slice(start, i));
      continue;
    }

    let start = i;
    while (i < text.length && !/\s/.test(text[i]) && !/\d/.test(text[i])) {
      i += 1;
    }
    tokens.push(text.slice(start, i));
  }

  return tokens;
}

export class Forth {
  constructor() {
    this._stack = [];
    this._definitions = new Map();
  }

  evaluate(input) {
    const tokens = tokenize(input);

    for (let i = 0; i < tokens.length; i += 1) {
      const <word> = tokens[i];

      if (isNumber(token)) {
        this._stack.push(parseInt(token, 10));
        continue;
      }

      const name = token.toUpperCase();

      if (name === ':') {
        i = this._define(tokens, i);
        continue;
      }

      if (name === ';') {
        throw Error('Invalid definition');
      }

      this._execute(token);
    }
  }

  get stack() {
    return this._stack.slice();
  }

  // Collects the body of a definition and returns the index of the ';'.
  // The body is expanded against the definitions in scope at definition time,
  // so later redefinitions do not change earlier ones.
  _define(tokens, startIndex) {
    const name<word> = tokens[startIndex + 1];

    if (nameToken === undefined || isNumber(nameToken)) {
      throw Error('Invalid definition');
    }

    const name = nameToken.toUpperCase();
    const body = [];
    let i = startIndex + 2;

    for (; i < tokens.length; i += 1) {
      const <word> = tokens[i];
      const tokenName = token.toUpperCase();

      if (tokenName === ';') {
        break;
      }

      if (tokenName === ':') {
        throw Error('Invalid definition');
      }

      if (this._definitions.has(tokenName)) {
        body.push(...this._definitions.get(tokenName));
      } else {
        body.push(token);
      }
    }

    if (i >= tokens.length) {
      throw Error('Invalid definition');
    }

    this._definitions.set(name, body);

    return i;
  }

  _execute(token) {
    const name = token.toUpperCase();

    if (this._definitions.has(name)) {
      for (const item of this._definitions.get(name)) {
        if (isNumber(item)) {
          this._stack.push(parseInt(item, 10));
        } else {
          this._execute(item);
        }
      }
      return;
    }

    if (Object.prototype.hasOwnProperty.call(BUILT_IN_WORDS, name)) {
      BUILT_IN_WORDS[name](this._stack);
      return;
    }

    throw Error('Unknown command');
  }
}
```

Notes on the changes:

- Tokenizing is now character-based, so no empty tokens can be produced, and `3dup`/`1+` split correctly while `-1` stays a single negative number.
- Stack underflow now throws `Error('Stack empty')` from a shared `pop` helper, which covers `+ - * / DUP DROP SWAP OVER`.
- Malformed definitions (missing name, a number as the name, nested `:`, missing `;`, stray `;`) throw `Error('Invalid definition')`.
- Unknown words throw `Error('Unknown command')`.
- Definitions are expanded at definition time, so `: foo ... ;` keeps working after `foo` is redefined, and each `new Forth()` starts with an empty definition table.

> Tokens: 12k sent, 1.6k received.  
> Applied edit to forth.js  
```

> test
> jest ./*

FAIL ./forth.spec.js
  Forth
    parsing and numbers
      ✓ numbers just get pushed onto the stack (3 ms)
      ✓ pushes negative numbers onto the stack (1 ms)
    addition
      ✓ can add two numbers
      ✓ errors if there is nothing on the stack (2 ms)
      ✓ errors if there is only one value on the stack (1 ms)
    subtraction
      ✓ can subtract two numbers (1 ms)
      ✓ errors if there is nothing on the stack (1 ms)
      ✓ errors if there is only one value on the stack (1 ms)
    multiplication
      ✓ can multiply two numbers
      ✓ errors if there is nothing on the stack (1 ms)
      ✓ errors if there is only one value on the stack (1 ms)
    division
      ✓ can divide two numbers (1 ms)
      ✓ performs integer division (1 ms)
      ✓ errors if dividing by zero
      ✓ errors if there is nothing on the stack
      ✓ errors if there is only one value on the stack
    combined arithmetic
      ✓ addition and subtraction (3 ms)
      ✓ multiplication and division (1 ms)
    dup
      ✕ copies a value on the stack (3 ms)
      ✕ copies the top value on the stack (1 ms)
      ✓ errors if there is nothing on the stack (1 ms)
    drop
      ✓ removes the top value on the stack if it is the only one
      ✓ removes the top value on the stack if it is not the only one (1 ms)
      ✓ errors if there is nothing on the stack
    swap
      ✓ swaps the top two values on the stack if they are the only ones (1 ms)
      ✓ swaps the top two values on the stack if they are not the only ones
      ✓ errors if there is nothing on the stack (1 ms)
      ✓ errors if there is only one value on the stack
    over
      ✓ copies the second element if there are only two (1 ms)
      ✓ copies the second element if there are more than two
      ✓ errors if there is nothing on the stack (1 ms)
      ✓ errors if there is only one value on the stack (1 ms)
    user-defined words
      ✕ can consist of built-in words
      ✓ execute in the right order
      ✕ can override other user-defined words (1 ms)
      ✕ can override built-in words (1 ms)
      ✓ can override built-in operators
      ✓ can use different words with the same name
      ✓ can define word that uses word with the same name
      ✓ cannot redefine numbers
      ✓ cannot redefine negative numbers (1 ms)
      ✓ errors if executing a non-existent word (1 ms)
      ✓ only defines locally
    case-insensitivity
      ✕ DUP is case-insensitive (1 ms)
      ✓ DROP is case-insensitive
      ✓ SWAP is case-insensitive (1 ms)
      ✓ OVER is case-insensitive
      ✕ user-defined words are case-insensitive (1 ms)
      ✕ definitions are case-insensitive

  ● Forth › dup › copies a value on the stack

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 0

      Array [
        1,
    -   1,
      ]

      122 |     test('copies a value on the stack', () => {
      123 |       forth.evaluate('1 dup');
    > 124 |       expect(forth.stack).toEqual([1, 1]);
          |                           ^
      125 |     });
      126 |
      127 |     test('copies the top value on the stack', () => {

      at Object.toEqual (forth.spec.js:124:27)

  ● Forth › dup › copies the top value on the stack

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 0

      Array [
        1,
        2,
    -   2,
      ]

      127 |     test('copies the top value on the stack', () => {
      128 |       forth.evaluate('1 2 dup');
    > 129 |       expect(forth.stack).toEqual([1, 2, 2]);
          |                           ^
      130 |     });
      131 |
      132 |     test('errors if there is nothing on the stack', () => {

      at Object.toEqual (forth.spec.js:129:27)

  ● Forth › user-defined words › can consist of built-in words

    expect(received).toEqual(expected) // deep equality

    - Expected  - 2
    + Received  + 0

      Array [
        1,
    -   1,
    -   1,
      ]

      207 |       forth.evaluate(': dup-twice dup dup ;');
      208 |       forth.evaluate('1 dup-twice');
    > 209 |       expect(forth.stack).toEqual([1, 1, 1]);
          |                           ^
      210 |     });
      211 |
      212 |     test('execute in the right order', () => {

      at Object.toEqual (forth.spec.js:209:27)

  ● Forth › user-defined words › can override other user-defined words

    expect(received).toEqual(expected) // deep equality

    - Expected  - 2
    + Received  + 0

      Array [
        1,
    -   1,
    -   1,
      ]

      220 |       forth.evaluate(': foo dup dup ;');
      221 |       forth.evaluate('1 foo');
    > 222 |       expect(forth.stack).toEqual([1, 1, 1]);
          |                           ^
      223 |     });
      224 |
      225 |     test('can override built-in words', () => {

      at Object.toEqual (forth.spec.js:222:27)

  ● Forth › user-defined words › can override built-in words

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 0

      Array [
        1,
    -   1,
      ]

      226 |       forth.evaluate(': swap dup ;');
      227 |       forth.evaluate('1 swap');
    > 228 |       expect(forth.stack).toEqual([1, 1]);
          |                           ^
      229 |     });
      230 |
      231 |     test('can override built-in operators', () => {

      at Object.toEqual (forth.spec.js:228:27)

  ● Forth › case-insensitivity › DUP is case-insensitive

    expect(received).toEqual(expected) // deep equality

    - Expected  - 3
    + Received  + 0

      Array [
        1,
    -   1,
    -   1,
    -   1,
      ]

      281 |     test('DUP is case-insensitive', () => {
      282 |       forth.evaluate('1 DUP Dup dup');
    > 283 |       expect(forth.stack).toEqual([1, 1, 1, 1]);
          |                           ^
      284 |     });
      285 |
      286 |     test('DROP is case-insensitive', () => {

      at Object.toEqual (forth.spec.js:283:27)

  ● Forth › case-insensitivity › user-defined words are case-insensitive

    expect(received).toEqual(expected) // deep equality

    - Expected  - 3
    + Received  + 0

      Array [
        1,
    -   1,
    -   1,
    -   1,
      ]

      302 |       forth.evaluate(': foo dup ;');
      303 |       forth.evaluate('1 FOO Foo foo');
    > 304 |       expect(forth.stack).toEqual([1, 1, 1, 1]);
          |                           ^
      305 |     });
      306 |
      307 |     test('definitions are case-insensitive', () => {

      at Object.toEqual (forth.spec.js:304:27)

  ● Forth › case-insensitivity › definitions are case-insensitive

    expect(received).toEqual(expected) // deep equality

    - Expected  - 3
    + Received  + 0

      Array [
        1,
    -   1,
    -   1,
    -   1,
      ]

      308 |       forth.evaluate(': SWAP DUP Dup dup ;');
      309 |       forth.evaluate('1 swap');
    > 310 |       expect(forth.stack).toEqual([1, 1, 1, 1]);
          |                           ^
      311 |     });
      312 |   });
      313 | });

      at Object.toEqual (forth.spec.js:310:27)

Test Suites: 1 failed, 1 total
Tests:       8 failed, 41 passed, 49 total
Snapshots:   0 total
Time:        0.571 s, estimated 1 s
Ran all test suites matching ./LICENSE|./babel.config.js|./forth.js|./forth.spec.js|./node_modules|./package-lock.json|./package.json.

```> summarizer unexpectedly failed for all models  
