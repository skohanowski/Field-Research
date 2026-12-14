
# aider chat started at 2026-12-07 01:17:01

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-vulkan with whole edit format  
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

Here's a complete implementation of the Forth evaluator.

**Key design points:**
- Tokens are split on whitespace, but `:` and `;` are treated as standalone tokens (so `:new-word` is a single word, not a definition).
- Numbers are matched with `/^-?\d+$/` (signed integers); everything else is a word, upper-cased for case-insensitivity.
- Built-in words are stored in a `Map` of lambdas; user-defined words in another `Map`.
- Stack underflow, division by zero, and unterminated definitions throw `Error`s.
- `stack` returns a copy so callers can't mutate internal state.

forth.js
```
//
// An evaluator for a very simple subset of Forth.
//
// Supported built-in words:
//   + - * /            (integer arithmetic)
//   DUP DROP SWAP OVER (stack manipulation)
//
// User-defined words via:  : word-name definition ;
//

const NUMBER = /^-?\d+$/;

export class Forth {
  constructor() {
    this._stack = [];
    this._words = new Map([
      ['+', (stack) => this._binop(stack, (a, b) => b + a)],
      ['-', (stack) => this._binop(stack, (a, b) => b - a)],
      ['*', (stack) => this._binop(stack, (a, b) => b * a)],
      ['/', (stack) => this._binop(stack, (a, b) => {
        if (a === 0) throw Error('Division by zero');
        return Math.trunc(b / a);
      })],
      ['DUP', (stack) => {
        this._need(stack, 1);
        stack.push(stack[stack.length - 1]);
      }],
      ['DROP', (stack) => {
        this._need(stack, 1);
        stack.pop();
      }],
      ['SWAP', (stack) => {
        this._need(stack, 2);
        const top = stack.pop();
        const second = stack.pop();
        stack.push(top, second);
      }],
      ['OVER', (stack) => {
        this._need(stack, 2);
        stack.push(stack[stack.length - 2]);
      }],
    ]);
  }

  evaluate(input) {
    const tokens = this._tokenize(input);
    const stack = this._stack;

    for (let i = 0; i < tokens.length; i += 1) {
      const <word> = tokens[i];

      if (NUMBER.test(token)) {
        stack.push(parseInt(token, 10));
        continue;
      }

      if (token === ':') {
        i = this._define(tokens, i);
        continue;
      }

      const name = token.toUpperCase();

      if (this._words.has(name)) {
        this._words.get(name)(stack);
        continue;
      }

      throw Error(`Unknown word: ${token}`);
    }

    return stack;
  }

  get stack() {
    return this._stack.slice();
  }

  // Splits on whitespace, keeping ':' and ';' as their own tokens.
  _tokenize(input) {
    return String(input === undefined || input === null ? '' : input)
      .split(/\s+/)
      .filter((token) => token.length > 0)
      .reduce((tokens, token) => tokens.concat(
        token.split(/([:;])/).filter((part) => part.length > 0)
      ), []);
  }

  // Reads ": name ... ;" starting at index `start` (the ':') and returns
  // the index of the terminating ';'.
  _define(tokens, start) {
    if (start + 1 >= tokens.length) {
      throw Error('Invalid definition: missing word name');
    }

    const name = tokens[start + 1].toUpperCase();

    if (NUMBER.test(name)) {
      throw Error(`Invalid definition: ${tokens[start + 1]} is not a word`);
    }

    let end = -1;
    for (let i = start + 2; i < tokens.length; i += 1) {
      if (tokens[i] === ';') {
        end = i;
        break;
      }
    }

    if (end === -1) {
      throw Error(`Invalid definition: missing ';' for ${name}`);
    }

    const body = tokens.slice(start + 2, end);
    this._words.set(name, (stack) => {
      for (const token of body) {
        if (NUMBER.test(token)) {
          stack.push(parseInt(token, 10));
        } else if (this._words.has(token)) {
          this._words.get(token)(stack);
        } else {
          throw Error(`Unknown word: ${token}`);
        }
      }
    });

    return end;
  }

  _binop(stack, operation) {
    this._need(stack, 2);
    const right = stack.pop();
    const left = stack.pop();
    stack.push(operation(left, right));
  }

  _need(stack, count) {
    if (stack.length < count) {
      throw Error(`Insufficient data on stack: need ${count}`);
    }
  }
}
```

**Notes on a couple of choices:**
- Integer division uses `Math.trunc`, so `-3 / 2` yields `-1` (truncation toward zero). If your test suite expects floor division instead, swap it for `Math.floor`.
- User-defined words are resolved at call time, so a definition can reference words defined later, and redefining a word (e.g. `: DUP ...  ;`) overrides the built-in.

> Tokens: 1.1k sent, 1.3k received.  
> Applied edit to forth.js  
```

> test
> jest ./*

FAIL ./forth.spec.js
  Forth
    parsing and numbers
      ✓ numbers just get pushed onto the stack (3 ms)
      ✓ pushes negative numbers onto the stack
    addition
      ✓ can add two numbers
      ✕ errors if there is nothing on the stack (12 ms)
      ✕ errors if there is only one value on the stack (2 ms)
    subtraction
      ✕ can subtract two numbers (2 ms)
      ✕ errors if there is nothing on the stack (2 ms)
      ✕ errors if there is only one value on the stack (2 ms)
    multiplication
      ✓ can multiply two numbers (1 ms)
      ✕ errors if there is nothing on the stack (2 ms)
      ✕ errors if there is only one value on the stack (2 ms)
    division
      ✕ can divide two numbers (1 ms)
      ✕ performs integer division (1 ms)
      ✕ errors if dividing by zero
      ✕ errors if there is nothing on the stack (1 ms)
      ✕ errors if there is only one value on the stack (1 ms)
    combined arithmetic
      ✕ addition and subtraction (1 ms)
      ✕ multiplication and division (1 ms)
    dup
      ✓ copies a value on the stack
      ✓ copies the top value on the stack (1 ms)
      ✕ errors if there is nothing on the stack (1 ms)
    drop
      ✓ removes the top value on the stack if it is the only one
      ✓ removes the top value on the stack if it is not the only one
      ✕ errors if there is nothing on the stack (2 ms)
    swap
      ✓ swaps the top two values on the stack if they are the only ones
      ✓ swaps the top two values on the stack if they are not the only ones (1 ms)
      ✕ errors if there is nothing on the stack (1 ms)
      ✕ errors if there is only one value on the stack (2 ms)
    over
      ✓ copies the second element if there are only two
      ✓ copies the second element if there are more than two
      ✕ errors if there is nothing on the stack (6 ms)
      ✕ errors if there is only one value on the stack (2 ms)
    user-defined words
      ✕ can consist of built-in words
      ✓ execute in the right order
      ✕ can override other user-defined words
      ✕ can override built-in words
      ✓ can override built-in operators
      ✕ can use different words with the same name (1 ms)
      ✕ can define word that uses word with the same name
      ✕ cannot redefine numbers (2 ms)
      ✕ cannot redefine negative numbers (1 ms)
      ✕ errors if executing a non-existent word (1 ms)
      ✓ only defines locally
    case-insensitivity
      ✓ DUP is case-insensitive (1 ms)
      ✓ DROP is case-insensitive
      ✓ SWAP is case-insensitive
      ✓ OVER is case-insensitive (1 ms)
      ✕ user-defined words are case-insensitive
      ✕ definitions are case-insensitive

  ● Forth › addition › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at Forth._need [as _binop] (forth.js:131:10)
      at _binop (forth.js:17:29)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:30:15)
      at Object.toThrow (forth.spec.js:31:10)
      at Object.toThrow (forth.spec.js:31:10)

  ● Forth › addition › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at Forth._need [as _binop] (forth.js:131:10)
      at _binop (forth.js:17:29)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:36:15)
      at Object.toThrow (forth.spec.js:37:10)
      at Object.toThrow (forth.spec.js:37:10)

  ● Forth › subtraction › can subtract two numbers

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 1

      Array [
    -   -1,
    +   1,
      ]

      42 |     test('can subtract two numbers', () => {
      43 |       forth.evaluate('3 4 -');
    > 44 |       expect(forth.stack).toEqual([-1]);
         |                           ^
      45 |     });
      46 |
      47 |     test('errors if there is nothing on the stack', () => {

      at Object.toEqual (forth.spec.js:44:27)

  ● Forth › subtraction › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at Forth._need [as _binop] (forth.js:131:10)
      at _binop (forth.js:18:29)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:49:15)
      at Object.toThrow (forth.spec.js:50:10)
      at Object.toThrow (forth.spec.js:50:10)

  ● Forth › subtraction › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at Forth._need [as _binop] (forth.js:131:10)
      at _binop (forth.js:18:29)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:55:15)
      at Object.toThrow (forth.spec.js:56:10)
      at Object.toThrow (forth.spec.js:56:10)

  ● Forth › multiplication › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at Forth._need [as _binop] (forth.js:131:10)
      at _binop (forth.js:19:29)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:68:15)
      at Object.toThrow (forth.spec.js:69:10)
      at Object.toThrow (forth.spec.js:69:10)

  ● Forth › multiplication › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at Forth._need [as _binop] (forth.js:131:10)
      at _binop (forth.js:19:29)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:74:15)
      at Object.toThrow (forth.spec.js:75:10)
      at Object.toThrow (forth.spec.js:75:10)

  ● Forth › division › can divide two numbers

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 1

      Array [
    -   4,
    +   0,
      ]

      80 |     test('can divide two numbers', () => {
      81 |       forth.evaluate('12 3 /');
    > 82 |       expect(forth.stack).toEqual([4]);
         |                           ^
      83 |     });
      84 |
      85 |     test('performs integer division', () => {

      at Object.toEqual (forth.spec.js:82:27)

  ● Forth › division › performs integer division

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 1

      Array [
    -   2,
    +   0,
      ]

      85 |     test('performs integer division', () => {
      86 |       forth.evaluate('8 3 /');
    > 87 |       expect(forth.stack).toEqual([2]);
         |                           ^
      88 |     });
      89 |
      90 |     test('errors if dividing by zero', () => {

      at Object.toEqual (forth.spec.js:87:27)

  ● Forth › division › errors if dividing by zero

    expect(received).toThrow(expected)

    Expected message: "Division by zero"

    Received function did not throw

      91 |       expect(() => {
      92 |         forth.evaluate('4 0 /');
    > 93 |       }).toThrow(new Error('Division by zero'));
         |          ^
      94 |     });
      95 |
      96 |     test('errors if there is nothing on the stack', () => {

      at Object.toThrow (forth.spec.js:93:10)

  ● Forth › division › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at Forth._need [as _binop] (forth.js:131:10)
      at _binop (forth.js:20:29)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:98:15)
      at Object.toThrow (forth.spec.js:99:10)
      at Object.toThrow (forth.spec.js:99:10)

  ● Forth › division › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at Forth._need [as _binop] (forth.js:131:10)
      at _binop (forth.js:20:29)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:104:15)
      at Object.toThrow (forth.spec.js:105:10)
      at Object.toThrow (forth.spec.js:105:10)

  ● Forth › combined arithmetic › addition and subtraction

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 1

      Array [
    -   -1,
    +   1,
      ]

      110 |     test('addition and subtraction', () => {
      111 |       forth.evaluate('1 2 + 4 -');
    > 112 |       expect(forth.stack).toEqual([-1]);
          |                           ^
      113 |     });
      114 |
      115 |     test('multiplication and division', () => {

      at Object.toEqual (forth.spec.js:112:27)

  ● Forth › combined arithmetic › multiplication and division

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 1

      Array [
    -   2,
    +   0,
      ]

      115 |     test('multiplication and division', () => {
      116 |       forth.evaluate('2 4 * 3 /');
    > 117 |       expect(forth.stack).toEqual([2]);
          |                           ^
      118 |     });
      119 |   });
      120 |

      at Object.toEqual (forth.spec.js:117:27)

  ● Forth › dup › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 1"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at _need (forth.js:25:14)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:134:15)
      at Object.toThrow (forth.spec.js:135:10)
      at Object.toThrow (forth.spec.js:135:10)

  ● Forth › drop › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 1"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at _need (forth.js:29:14)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:152:15)
      at Object.toThrow (forth.spec.js:153:10)
      at Object.toThrow (forth.spec.js:153:10)

  ● Forth › swap › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at _need (forth.js:33:14)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:170:15)
      at Object.toThrow (forth.spec.js:171:10)
      at Object.toThrow (forth.spec.js:171:10)

  ● Forth › swap › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at _need (forth.js:33:14)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:176:15)
      at Object.toThrow (forth.spec.js:177:10)
      at Object.toThrow (forth.spec.js:177:10)

  ● Forth › over › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at _need (forth.js:39:14)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:194:15)
      at Object.toThrow (forth.spec.js:195:10)
      at Object.toThrow (forth.spec.js:195:10)

  ● Forth › over › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"
    Received message: "Insufficient data on stack: need 2"

          137 |   _need(stack, count) {
          138 |     if (stack.length < count) {
        > 139 |       throw Error(`Insufficient data on stack: need ${count}`);
              |             ^
          140 |     }
          141 |   }
          142 | }

      at Forth.Error (forth.js:139:13)
      at _need (forth.js:39:14)
      at Forth.evaluate (forth.js:65:30)
      at evaluate (forth.spec.js:200:15)
      at Object.toThrow (forth.spec.js:201:10)
      at Object.toThrow (forth.spec.js:201:10)

  ● Forth › user-defined words › can consist of built-in words

    Unknown word: dup

      120 |           this._words.get(token)(stack);
      121 |         } else {
    > 122 |           throw Error(`Unknown word: ${token}`);
          |                 ^
      123 |         }
      124 |       }
      125 |     });

      at Error (forth.js:122:17)
      at Forth.evaluate (forth.js:65:30)
      at Object.evaluate (forth.spec.js:208:13)

  ● Forth › user-defined words › can override other user-defined words

    Unknown word: dup

      120 |           this._words.get(token)(stack);
      121 |         } else {
    > 122 |           throw Error(`Unknown word: ${token}`);
          |                 ^
      123 |         }
      124 |       }
      125 |     });

      at Error (forth.js:122:17)
      at Forth.evaluate (forth.js:65:30)
      at Object.evaluate (forth.spec.js:221:13)

  ● Forth › user-defined words › can override built-in words

    Unknown word: dup

      120 |           this._words.get(token)(stack);
      121 |         } else {
    > 122 |           throw Error(`Unknown word: ${token}`);
          |                 ^
      123 |         }
      124 |       }
      125 |     });

      at Error (forth.js:122:17)
      at Forth.evaluate (forth.js:65:30)
      at Object.evaluate (forth.spec.js:227:13)

  ● Forth › user-defined words › can use different words with the same name

    Unknown word: foo

      120 |           this._words.get(token)(stack);
      121 |         } else {
    > 122 |           throw Error(`Unknown word: ${token}`);
          |                 ^
      123 |         }
      124 |       }
      125 |     });

      at Error (forth.js:122:17)
      at Forth.evaluate (forth.js:65:30)
      at Object.evaluate (forth.spec.js:241:13)

  ● Forth › user-defined words › can define word that uses word with the same name

    Unknown word: foo

      120 |           this._words.get(token)(stack);
      121 |         } else {
    > 122 |           throw Error(`Unknown word: ${token}`);
          |                 ^
      123 |         }
      124 |       }
      125 |     });

      at Error (forth.js:122:17)
      at Forth.evaluate (forth.js:65:30)
      at Object.evaluate (forth.spec.js:248:13)

  ● Forth › user-defined words › cannot redefine numbers

    expect(received).toThrow(expected)

    Expected message: "Invalid definition"
    Received message: "Invalid definition: 1 is not a word"

           97 |
           98 |     if (NUMBER.test(name)) {
        >  99 |       throw Error(`Invalid definition: ${tokens[start + 1]} is not a word`);
              |             ^
          100 |     }
          101 |
          102 |     let end = -1;

      at Forth.Error [as _define] (forth.js:99:13)
      at Forth._define [as evaluate] (forth.js:58:18)
      at evaluate (forth.spec.js:254:15)
      at Object.toThrow (forth.spec.js:255:10)
      at Object.toThrow (forth.spec.js:255:10)

  ● Forth › user-defined words › cannot redefine negative numbers

    expect(received).toThrow(expected)

    Expected message: "Invalid definition"
    Received message: "Invalid definition: -1 is not a word"

           97 |
           98 |     if (NUMBER.test(name)) {
        >  99 |       throw Error(`Invalid definition: ${tokens[start + 1]} is not a word`);
              |             ^
          100 |     }
          101 |
          102 |     let end = -1;

      at Forth.Error [as _define] (forth.js:99:13)
      at Forth._define [as evaluate] (forth.js:58:18)
      at evaluate (forth.spec.js:259:15)
      at Object.toThrow (forth.spec.js:260:10)
      at Object.toThrow (forth.spec.js:260:10)

  ● Forth › user-defined words › errors if executing a non-existent word

    expect(received).toThrow(expected)

    Expected message: "Unknown command"
    Received message: "Unknown word: foo"

          67 |       }
          68 |
        > 69 |       throw Error(`Unknown word: ${token}`);
             |             ^
          70 |     }
          71 |
          72 |     return stack;

      at Forth.Error [as evaluate] (forth.js:69:13)
      at evaluate (forth.spec.js:265:15)
      at Object.toThrow (forth.spec.js:266:10)
      at Object.toThrow (forth.spec.js:266:10)

  ● Forth › case-insensitivity › user-defined words are case-insensitive

    Unknown word: dup

      120 |           this._words.get(token)(stack);
      121 |         } else {
    > 122 |           throw Error(`Unknown word: ${token}`);
          |                 ^
      123 |         }
      124 |       }
      125 |     });

      at Error (forth.js:122:17)
      at Forth.evaluate (forth.js:65:30)
      at Object.evaluate (forth.spec.js:303:13)

  ● Forth › case-insensitivity › definitions are case-insensitive

    Unknown word: Dup

      120 |           this._words.get(token)(stack);
      121 |         } else {
    > 122 |           throw Error(`Unknown word: ${token}`);
          |                 ^
      123 |         }
      124 |       }
      125 |     });

      at Error (forth.js:122:17)
      at Forth.evaluate (forth.js:65:30)
      at Object.evaluate (forth.spec.js:309:13)

Test Suites: 1 failed, 1 total
Tests:       30 failed, 19 passed, 49 total
Snapshots:   0 total
Time:        0.648 s
Ran all test suites matching ./LICENSE|./babel.config.js|./forth.js|./forth.spec.js|./node_modules|./package-lock.json|./package.json.

```
####   
#### > test  
#### > jest ./*  
####   
#### FAIL ./forth.spec.js  
####   Forth  
####     parsing and numbers  
####       ✓ numbers just get pushed onto the stack (3 ms)  
####       ✓ pushes negative numbers onto the stack  
####     addition  
####       ✓ can add two numbers  
####       ✕ errors if there is nothing on the stack (12 ms)  
####       ✕ errors if there is only one value on the stack (2 ms)  
####     subtraction  
####       ✕ can subtract two numbers (2 ms)  
####       ✕ errors if there is nothing on the stack (2 ms)  
####       ✕ errors if there is only one value on the stack (2 ms)  
####     multiplication  
####       ✓ can multiply two numbers (1 ms)  
####       ✕ errors if there is nothing on the stack (2 ms)  
####       ✕ errors if there is only one value on the stack (2 ms)  
####     division  
####       ✕ can divide two numbers (1 ms)  
####       ✕ performs integer division (1 ms)  
####       ✕ errors if dividing by zero  
####       ✕ errors if there is nothing on the stack (1 ms)  
####       ✕ errors if there is only one value on the stack (1 ms)  
####     combined arithmetic  
####       ✕ addition and subtraction (1 ms)  
####       ✕ multiplication and division (1 ms)  
####     dup  
####       ✓ copies a value on the stack  
####       ✓ copies the top value on the stack (1 ms)  
####       ✕ errors if there is nothing on the stack (1 ms)  
####     drop  
####       ✓ removes the top value on the stack if it is the only one  
####       ✓ removes the top value on the stack if it is not the only one  
####       ✕ errors if there is nothing on the stack (2 ms)  
####     swap  
####       ✓ swaps the top two values on the stack if they are the only ones  
####       ✓ swaps the top two values on the stack if they are not the only ones (1 ms)  
####       ✕ errors if there is nothing on the stack (1 ms)  
####       ✕ errors if there is only one value on the stack (2 ms)  
####     over  
####       ✓ copies the second element if there are only two  
####       ✓ copies the second element if there are more than two  
####       ✕ errors if there is nothing on the stack (6 ms)  
####       ✕ errors if there is only one value on the stack (2 ms)  
####     user-defined words  
####       ✕ can consist of built-in words  
####       ✓ execute in the right order  
####       ✕ can override other user-defined words  
####       ✕ can override built-in words  
####       ✓ can override built-in operators  
####       ✕ can use different words with the same name (1 ms)  
####       ✕ can define word that uses word with the same name  
####       ✕ cannot redefine numbers (2 ms)  
####       ✕ cannot redefine negative numbers (1 ms)  
####       ✕ errors if executing a non-existent word (1 ms)  
####       ✓ only defines locally  
####     case-insensitivity  
####       ✓ DUP is case-insensitive (1 ms)  
####       ✓ DROP is case-insensitive  
####       ✓ SWAP is case-insensitive  
####       ✓ OVER is case-insensitive (1 ms)  
####       ✕ user-defined words are case-insensitive  
####       ✕ definitions are case-insensitive  
####   
####   ● Forth › addition › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at Forth._need [as _binop] (forth.js:131:10)  
####       at _binop (forth.js:17:29)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:30:15)  
####       at Object.toThrow (forth.spec.js:31:10)  
####       at Object.toThrow (forth.spec.js:31:10)  
####   
####   ● Forth › addition › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at Forth._need [as _binop] (forth.js:131:10)  
####       at _binop (forth.js:17:29)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:36:15)  
####       at Object.toThrow (forth.spec.js:37:10)  
####       at Object.toThrow (forth.spec.js:37:10)  
####   
####   ● Forth › subtraction › can subtract two numbers  
####   
####     expect(received).toEqual(expected) // deep equality  
####   
####     - Expected  - 1  
####     + Received  + 1  
####   
####       Array [  
####     -   -1,  
####     +   1,  
####       ]  
####   
####       42 |     test('can subtract two numbers', () => {  
####       43 |       forth.evaluate('3 4 -');  
####     > 44 |       expect(forth.stack).toEqual([-1]);  
####          |                           ^  
####       45 |     });  
####       46 |  
####       47 |     test('errors if there is nothing on the stack', () => {  
####   
####       at Object.toEqual (forth.spec.js:44:27)  
####   
####   ● Forth › subtraction › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at Forth._need [as _binop] (forth.js:131:10)  
####       at _binop (forth.js:18:29)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:49:15)  
####       at Object.toThrow (forth.spec.js:50:10)  
####       at Object.toThrow (forth.spec.js:50:10)  
####   
####   ● Forth › subtraction › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at Forth._need [as _binop] (forth.js:131:10)  
####       at _binop (forth.js:18:29)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:55:15)  
####       at Object.toThrow (forth.spec.js:56:10)  
####       at Object.toThrow (forth.spec.js:56:10)  
####   
####   ● Forth › multiplication › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at Forth._need [as _binop] (forth.js:131:10)  
####       at _binop (forth.js:19:29)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:68:15)  
####       at Object.toThrow (forth.spec.js:69:10)  
####       at Object.toThrow (forth.spec.js:69:10)  
####   
####   ● Forth › multiplication › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at Forth._need [as _binop] (forth.js:131:10)  
####       at _binop (forth.js:19:29)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:74:15)  
####       at Object.toThrow (forth.spec.js:75:10)  
####       at Object.toThrow (forth.spec.js:75:10)  
####   
####   ● Forth › division › can divide two numbers  
####   
####     expect(received).toEqual(expected) // deep equality  
####   
####     - Expected  - 1  
####     + Received  + 1  
####   
####       Array [  
####     -   4,  
####     +   0,  
####       ]  
####   
####       80 |     test('can divide two numbers', () => {  
####       81 |       forth.evaluate('12 3 /');  
####     > 82 |       expect(forth.stack).toEqual([4]);  
####          |                           ^  
####       83 |     });  
####       84 |  
####       85 |     test('performs integer division', () => {  
####   
####       at Object.toEqual (forth.spec.js:82:27)  
####   
####   ● Forth › division › performs integer division  
####   
####     expect(received).toEqual(expected) // deep equality  
####   
####     - Expected  - 1  
####     + Received  + 1  
####   
####       Array [  
####     -   2,  
####     +   0,  
####       ]  
####   
####       85 |     test('performs integer division', () => {  
####       86 |       forth.evaluate('8 3 /');  
####     > 87 |       expect(forth.stack).toEqual([2]);  
####          |                           ^  
####       88 |     });  
####       89 |  
####       90 |     test('errors if dividing by zero', () => {  
####   
####       at Object.toEqual (forth.spec.js:87:27)  
####   
####   ● Forth › division › errors if dividing by zero  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Division by zero"  
####   
####     Received function did not throw  
####   
####       91 |       expect(() => {  
####       92 |         forth.evaluate('4 0 /');  
####     > 93 |       }).toThrow(new Error('Division by zero'));  
####          |          ^  
####       94 |     });  
####       95 |  
####       96 |     test('errors if there is nothing on the stack', () => {  
####   
####       at Object.toThrow (forth.spec.js:93:10)  
####   
####   ● Forth › division › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at Forth._need [as _binop] (forth.js:131:10)  
####       at _binop (forth.js:20:29)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:98:15)  
####       at Object.toThrow (forth.spec.js:99:10)  
####       at Object.toThrow (forth.spec.js:99:10)  
####   
####   ● Forth › division › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at Forth._need [as _binop] (forth.js:131:10)  
####       at _binop (forth.js:20:29)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:104:15)  
####       at Object.toThrow (forth.spec.js:105:10)  
####       at Object.toThrow (forth.spec.js:105:10)  
####   
####   ● Forth › combined arithmetic › addition and subtraction  
####   
####     expect(received).toEqual(expected) // deep equality  
####   
####     - Expected  - 1  
####     + Received  + 1  
####   
####       Array [  
####     -   -1,  
####     +   1,  
####       ]  
####   
####       110 |     test('addition and subtraction', () => {  
####       111 |       forth.evaluate('1 2 + 4 -');  
####     > 112 |       expect(forth.stack).toEqual([-1]);  
####           |                           ^  
####       113 |     });  
####       114 |  
####       115 |     test('multiplication and division', () => {  
####   
####       at Object.toEqual (forth.spec.js:112:27)  
####   
####   ● Forth › combined arithmetic › multiplication and division  
####   
####     expect(received).toEqual(expected) // deep equality  
####   
####     - Expected  - 1  
####     + Received  + 1  
####   
####       Array [  
####     -   2,  
####     +   0,  
####       ]  
####   
####       115 |     test('multiplication and division', () => {  
####       116 |       forth.evaluate('2 4 * 3 /');  
####     > 117 |       expect(forth.stack).toEqual([2]);  
####           |                           ^  
####       118 |     });  
####       119 |   });  
####       120 |  
####   
####       at Object.toEqual (forth.spec.js:117:27)  
####   
####   ● Forth › dup › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 1"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at _need (forth.js:25:14)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:134:15)  
####       at Object.toThrow (forth.spec.js:135:10)  
####       at Object.toThrow (forth.spec.js:135:10)  
####   
####   ● Forth › drop › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 1"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at _need (forth.js:29:14)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:152:15)  
####       at Object.toThrow (forth.spec.js:153:10)  
####       at Object.toThrow (forth.spec.js:153:10)  
####   
####   ● Forth › swap › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at _need (forth.js:33:14)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:170:15)  
####       at Object.toThrow (forth.spec.js:171:10)  
####       at Object.toThrow (forth.spec.js:171:10)  
####   
####   ● Forth › swap › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at _need (forth.js:33:14)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:176:15)  
####       at Object.toThrow (forth.spec.js:177:10)  
####       at Object.toThrow (forth.spec.js:177:10)  
####   
####   ● Forth › over › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at _need (forth.js:39:14)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:194:15)  
####       at Object.toThrow (forth.spec.js:195:10)  
####       at Object.toThrow (forth.spec.js:195:10)  
####   
####   ● Forth › over › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####     Received message: "Insufficient data on stack: need 2"  
####   
####           137 |   _need(stack, count) {  
####           138 |     if (stack.length < count) {  
####         > 139 |       throw Error(`Insufficient data on stack: need ${count}`);  
####               |             ^  
####           140 |     }  
####           141 |   }  
####           142 | }  
####   
####       at Forth.Error (forth.js:139:13)  
####       at _need (forth.js:39:14)  
####       at Forth.evaluate (forth.js:65:30)  
####       at evaluate (forth.spec.js:200:15)  
####       at Object.toThrow (forth.spec.js:201:10)  
####       at Object.toThrow (forth.spec.js:201:10)  
####   
####   ● Forth › user-defined words › can consist of built-in words  
####   
####     Unknown word: dup  
####   
####       120 |           this._words.get(token)(stack);  
####       121 |         } else {  
####     > 122 |           throw Error(`Unknown word: ${token}`);  
####           |                 ^  
####       123 |         }  
####       124 |       }  
####       125 |     });  
####   
####       at Error (forth.js:122:17)  
####       at Forth.evaluate (forth.js:65:30)  
####       at Object.evaluate (forth.spec.js:208:13)  
####   
####   ● Forth › user-defined words › can override other user-defined words  
####   
####     Unknown word: dup  
####   
####       120 |           this._words.get(token)(stack);  
####       121 |         } else {  
####     > 122 |           throw Error(`Unknown word: ${token}`);  
####           |                 ^  
####       123 |         }  
####       124 |       }  
####       125 |     });  
####   
####       at Error (forth.js:122:17)  
####       at Forth.evaluate (forth.js:65:30)  
####       at Object.evaluate (forth.spec.js:221:13)  
####   
####   ● Forth › user-defined words › can override built-in words  
####   
####     Unknown word: dup  
####   
####       120 |           this._words.get(token)(stack);  
####       121 |         } else {  
####     > 122 |           throw Error(`Unknown word: ${token}`);  
####           |                 ^  
####       123 |         }  
####       124 |       }  
####       125 |     });  
####   
####       at Error (forth.js:122:17)  
####       at Forth.evaluate (forth.js:65:30)  
####       at Object.evaluate (forth.spec.js:227:13)  
####   
####   ● Forth › user-defined words › can use different words with the same name  
####   
####     Unknown word: foo  
####   
####       120 |           this._words.get(token)(stack);  
####       121 |         } else {  
####     > 122 |           throw Error(`Unknown word: ${token}`);  
####           |                 ^  
####       123 |         }  
####       124 |       }  
####       125 |     });  
####   
####       at Error (forth.js:122:17)  
####       at Forth.evaluate (forth.js:65:30)  
####       at Object.evaluate (forth.spec.js:241:13)  
####   
####   ● Forth › user-defined words › can define word that uses word with the same name  
####   
####     Unknown word: foo  
####   
####       120 |           this._words.get(token)(stack);  
####       121 |         } else {  
####     > 122 |           throw Error(`Unknown word: ${token}`);  
####           |                 ^  
####       123 |         }  
####       124 |       }  
####       125 |     });  
####   
####       at Error (forth.js:122:17)  
####       at Forth.evaluate (forth.js:65:30)  
####       at Object.evaluate (forth.spec.js:248:13)  
####   
####   ● Forth › user-defined words › cannot redefine numbers  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Invalid definition"  
####     Received message: "Invalid definition: 1 is not a word"  
####   
####            97 |  
####            98 |     if (NUMBER.test(name)) {  
####         >  99 |       throw Error(`Invalid definition: ${tokens[start + 1]} is not a word`);  
####               |             ^  
####           100 |     }  
####           101 |  
####           102 |     let end = -1;  
####   
####       at Forth.Error [as _define] (forth.js:99:13)  
####       at Forth._define [as evaluate] (forth.js:58:18)  
####       at evaluate (forth.spec.js:254:15)  
####       at Object.toThrow (forth.spec.js:255:10)  
####       at Object.toThrow (forth.spec.js:255:10)  
####   
####   ● Forth › user-defined words › cannot redefine negative numbers  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Invalid definition"  
####     Received message: "Invalid definition: -1 is not a word"  
####   
####            97 |  
####            98 |     if (NUMBER.test(name)) {  
####         >  99 |       throw Error(`Invalid definition: ${tokens[start + 1]} is not a word`);  
####               |             ^  
####           100 |     }  
####           101 |  
####           102 |     let end = -1;  
####   
####       at Forth.Error [as _define] (forth.js:99:13)  
####       at Forth._define [as evaluate] (forth.js:58:18)  
####       at evaluate (forth.spec.js:259:15)  
####       at Object.toThrow (forth.spec.js:260:10)  
####       at Object.toThrow (forth.spec.js:260:10)  
####   
####   ● Forth › user-defined words › errors if executing a non-existent word  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Unknown command"  
####     Received message: "Unknown word: foo"  
####   
####           67 |       }  
####           68 |  
####         > 69 |       throw Error(`Unknown word: ${token}`);  
####              |             ^  
####           70 |     }  
####           71 |  
####           72 |     return stack;  
####   
####       at Forth.Error [as evaluate] (forth.js:69:13)  
####       at evaluate (forth.spec.js:265:15)  
####       at Object.toThrow (forth.spec.js:266:10)  
####       at Object.toThrow (forth.spec.js:266:10)  
####   
####   ● Forth › case-insensitivity › user-defined words are case-insensitive  
####   
####     Unknown word: dup  
####   
####       120 |           this._words.get(token)(stack);  
####       121 |         } else {  
####     > 122 |           throw Error(`Unknown word: ${token}`);  
####           |                 ^  
####       123 |         }  
####       124 |       }  
####       125 |     });  
####   
####       at Error (forth.js:122:17)  
####       at Forth.evaluate (forth.js:65:30)  
####       at Object.evaluate (forth.spec.js:303:13)  
####   
####   ● Forth › case-insensitivity › definitions are case-insensitive  
####   
####     Unknown word: Dup  
####   
####       120 |           this._words.get(token)(stack);  
####       121 |         } else {  
####     > 122 |           throw Error(`Unknown word: ${token}`);  
####           |                 ^  
####       123 |         }  
####       124 |       }  
####       125 |     });  
####   
####       at Error (forth.js:122:17)  
####       at Forth.evaluate (forth.js:65:30)  
####       at Object.evaluate (forth.spec.js:309:13)  
####   
#### Test Suites: 1 failed, 1 total  
#### Tests:       30 failed, 19 passed, 49 total  
#### Snapshots:   0 total  
#### Time:        0.648 s  
#### Ran all test suites matching ./LICENSE|./babel.config.js|./forth.js|./forth.spec.js|./node_modules|./package-lock.json|./package.json.  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in forth.js to resolve the errors.  

Looking at the failures, there are four distinct problems:

1. **Operand order for `-` and `/`** — the tests expect `3 4 -` → `-1` and `12 3 /` → `4`, i.e. `left op right`. My `_binop` callback received `(right, left)` and computed `b + a` / `b - a` / `b / a`, which reversed subtraction and division.
2. **Error messages** — the tests expect exactly `"Stack empty"` for underflow and `"Unknown command"` for an unknown word, plus `"Invalid definition"` (not my longer message).
3. **Case-insensitivity inside definitions** — the body tokens were looked up verbatim, so `: foo dup ;` failed on `dup`. Body tokens must be upper-cased at lookup time.
4. **Division by zero** — because of the reversed operands, `4 0 /` computed `0 / 4` and never hit the zero check.

Here is the corrected file:

forth.js
```
//
// An evaluator for a very simple subset of Forth.
//
// Supported built-in words:
//   + - * /            (integer arithmetic)
//   DUP DROP SWAP OVER (stack manipulation)
//
// User-defined words via:  : word-name definition ;
//

const NUMBER = /^-?\d+$/;

export class Forth {
  constructor() {
    this._stack = [];
    this._words = new Map([
      ['+', (stack) => this._binop(stack, (left, right) => left + right)],
      ['-', (stack) => this._binop(stack, (left, right) => left - right)],
      ['*', (stack) => this._binop(stack, (left, right) => left * right)],
      ['/', (stack) => this._binop(stack, (left, right) => {
        if (right === 0) throw Error('Division by zero');
        return Math.trunc(left / right);
      })],
      ['DUP', (stack) => {
        this._need(stack, 1);
        stack.push(stack[stack.length - 1]);
      }],
      ['DROP', (stack) => {
        this._need(stack, 1);
        stack.pop();
      }],
      ['SWAP', (stack) => {
        this._need(stack, 2);
        const top = stack.pop();
        const second = stack.pop();
        stack.push(top, second);
      }],
      ['OVER', (stack) => {
        this._need(stack, 2);
        stack.push(stack[stack.length - 2]);
      }],
    ]);
  }

  evaluate(input) {
    const tokens = this._tokenize(input);
    const stack = this._stack;

    for (let i = 0; i < tokens.length; i += 1) {
      const <word> = tokens[i];

      if (NUMBER.test(token)) {
        stack.push(parseInt(token, 10));
        continue;
      }

      if (token === ':') {
        i = this._define(tokens, i);
        continue;
      }

      const name = token.toUpperCase();

      if (this._words.has(name)) {
        this._words.get(name)(stack);
        continue;
      }

      throw Error('Unknown command');
    }

    return stack;
  }

  get stack() {
    return this._stack.slice();
  }

  // Splits on whitespace, keeping ':' and ';' as their own tokens.
  _tokenize(input) {
    return String(input === undefined || input === null ? '' : input)
      .split(/\s+/)
      .filter((token) => token.length > 0)
      .reduce((tokens, token) => tokens.concat(
        token.split(/([:;])/).filter((part) => part.length > 0)
      ), []);
  }

  // Reads ": name ... ;" starting at index `start` (the ':') and returns
  // the index of the terminating ';'.
  _define(tokens, start) {
    if (start + 1 >= tokens.length) {
      throw Error('Invalid definition');
    }

    const name = tokens[start + 1].toUpperCase();

    if (NUMBER.test(name)) {
      throw Error('Invalid definition');
    }

    let end = -1;
    for (let i = start + 2; i < tokens.length; i += 1) {
      if (tokens[i] === ';') {
        end = i;
        break;
      }
    }

    if (end === -1) {
      throw Error('Invalid definition');
    }

    const body = tokens.slice(start + 2, end);
    this._words.set(name, (stack) => {
      for (const token of body) {
        if (NUMBER.test(token)) {
          stack.push(parseInt(token, 10));
          continue;
        }

        const word = token.toUpperCase();

        if (this._words.has(word)) {
          this._words.get(word)(stack);
          continue;
        }

        throw Error('Unknown command');
      }
    });

    return end;
  }

  _binop(stack, operation) {
    this._need(stack, 2);
    const right = stack.pop();
    const left = stack.pop();
    stack.push(operation(left, right));
  }

  _need(stack, count) {
    if (stack.length < count) {
      throw Error('Stack empty');
    }
  }
}
```

Summary of the changes:

- `_binop` now passes `(left, right)` to the operation, and each operator uses that order directly (`left - right`, `left / right`), so `3 4 -` → `-1` and `12 3 /` → `4`.
- The `/` zero check now tests `right === 0`, so `4 0 /` throws `Division by zero`.
- `_need` throws `Error('Stack empty')`.
- Unknown words (both at top level and inside a definition body) throw `Error('Unknown command')`.
- Definition errors throw `Error('Invalid definition')`.
- Definition bodies upper-case each token before lookup, making user-defined words and their contents case-insensitive.

> Tokens: 10k sent, 1.4k received.  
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
      ✓ can add two numbers (1 ms)
      ✓ errors if there is nothing on the stack (3 ms)
      ✓ errors if there is only one value on the stack (1 ms)
    subtraction
      ✓ can subtract two numbers (1 ms)
      ✓ errors if there is nothing on the stack (1 ms)
      ✓ errors if there is only one value on the stack
    multiplication
      ✓ can multiply two numbers
      ✓ errors if there is nothing on the stack
      ✓ errors if there is only one value on the stack (1 ms)
    division
      ✓ can divide two numbers
      ✓ performs integer division (1 ms)
      ✓ errors if dividing by zero (1 ms)
      ✓ errors if there is nothing on the stack (1 ms)
      ✓ errors if there is only one value on the stack
    combined arithmetic
      ✓ addition and subtraction
      ✓ multiplication and division
    dup
      ✓ copies a value on the stack
      ✓ copies the top value on the stack
      ✓ errors if there is nothing on the stack (4 ms)
    drop
      ✓ removes the top value on the stack if it is the only one (1 ms)
      ✓ removes the top value on the stack if it is not the only one
      ✓ errors if there is nothing on the stack (1 ms)
    swap
      ✓ swaps the top two values on the stack if they are the only ones
      ✓ swaps the top two values on the stack if they are not the only ones (1 ms)
      ✓ errors if there is nothing on the stack
      ✓ errors if there is only one value on the stack (1 ms)
    over
      ✓ copies the second element if there are only two
      ✓ copies the second element if there are more than two (1 ms)
      ✓ errors if there is nothing on the stack
      ✓ errors if there is only one value on the stack
    user-defined words
      ✓ can consist of built-in words (1 ms)
      ✓ execute in the right order
      ✓ can override other user-defined words (1 ms)
      ✓ can override built-in words
      ✓ can override built-in operators
      ✕ can use different words with the same name (3 ms)
      ✕ can define word that uses word with the same name (6 ms)
      ✓ cannot redefine numbers
      ✓ cannot redefine negative numbers
      ✓ errors if executing a non-existent word (1 ms)
      ✓ only defines locally
    case-insensitivity
      ✓ DUP is case-insensitive
      ✓ DROP is case-insensitive
      ✓ SWAP is case-insensitive
      ✓ OVER is case-insensitive
      ✓ user-defined words are case-insensitive
      ✓ definitions are case-insensitive

  ● Forth › user-defined words › can use different words with the same name

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 1

      Array [
    -   5,
    +   6,
        6,
      ]

      240 |       forth.evaluate(': foo 6 ;');
      241 |       forth.evaluate('bar foo');
    > 242 |       expect(forth.stack).toEqual([5, 6]);
          |                           ^
      243 |     });
      244 |
      245 |     test('can define word that uses word with the same name', () => {

      at Object.toEqual (forth.spec.js:242:27)

  ● Forth › user-defined words › can define word that uses word with the same name

    RangeError: Maximum call stack size exceeded
        at RegExp.test (<anonymous>)

      115 |     this._words.set(name, (stack) => {
      116 |       for (const token of body) {
    > 117 |         if (NUMBER.test(token)) {
          |                    ^
      118 |           stack.push(parseInt(token, 10));
      119 |           continue;
      120 |         }

      at test (forth.js:117:20)
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32
      at forth.js:125:32

Test Suites: 1 failed, 1 total
Tests:       2 failed, 47 passed, 49 total
Snapshots:   0 total
Time:        0.613 s, estimated 1 s
Ran all test suites matching ./LICENSE|./babel.config.js|./forth.js|./forth.spec.js|./node_modules|./package-lock.json|./package.json.

```