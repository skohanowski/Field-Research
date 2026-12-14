
# aider chat started at 2026-12-07 05:02:51

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-hip with whole edit format  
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

I'll implement the Forth evaluator with support for arithmetic operations, stack manipulation, and user-defined words.

forth.js
```
//
// Evaluator for a very simple subset of Forth.
//

const BUILT_IN_WORDS = {
  '+': (stack) => {
    const a = stack.pop();
    const b = stack.pop();
    stack.push(b + a);
  },
  '-': (stack) => {
    const a = stack.pop();
    const b = stack.pop();
    stack.push(b - a);
  },
  '*': (stack) => {
    const a = stack.pop();
    const b = stack.pop();
    stack.push(b * a);
  },
  '/': (stack) => {
    const a = stack.pop();
    const b = stack.pop();
    stack.push(Math.trunc(b / a));
  },
  DUP: (stack) => {
    stack.push(stack[stack.length - 1]);
  },
  DROP: (stack) => {
    stack.pop();
  },
  SWAP: (stack) => {
    const a = stack.pop();
    const b = stack.pop();
    stack.push(a);
    stack.push(b);
  },
  OVER: (stack) => {
    stack.push(stack[stack.length - 2]);
  },
};

export class Forth {
  constructor() {
    this._stack = [];
    this._definitions = {};
  }

  evaluate(input) {
    const tokens = this._tokenize(input);
    let i = 0;

    while (i < tokens.length) {
      const <word> = tokens[i];

      if (/^\d+$/.test(token)) {
        this._stack.push(parseInt(token, 10));
        i++;
      } else if (token === ':') {
        i = this._parseDefinition(tokens, i);
      } else if (token === ';') {
        throw Error('Invalid token: ;');
      } else {
        const upper<word> = token.toUpperCase();
        if (this._definitions[upperToken]) {
          this._definitions[upperToken](this._stack);
        } else if (BUILT_IN_WORDS[upperToken]) {
          BUILT_IN_WORDS[upperToken](this._stack);
        } else {
          throw Error(`Unknown word: ${token}`);
        }
        i++;
      }
    }
  }

  get stack() {
    return this._stack;
  }

  _tokenize(input) {
    return input
      .trim()
      .split(/\s+/)
      .filter((token) => token.length > 0);
  }

  _parseDefinition(tokens, startIndex) {
    if (startIndex + 1 >= tokens.length) {
      throw Error('Invalid definition: missing word name');
    }

    const wordName = tokens[startIndex + 1].toUpperCase();
    let i = startIndex + 2;
    const body = [];

    while (i < tokens.length && tokens[i] !== ';') {
      body.push(tokens[i]);
      i++;
    }

    if (i >= tokens.length) {
      throw Error('Invalid definition: missing ;');
    }

    this._definitions[wordName] = (stack) => {
      const savedStack = [...stack];
      stack.length = 0;
      stack.push(...savedStack);
      this.evaluate(body.join(' '));
    };

    return i + 1;
  }
}
```

The implementation includes:

- **Arithmetic operations**: `+`, `-`, `*`, `/` (with integer division using `Math.trunc`)
- **Stack manipulation**: `DUP`, `DROP`, `SWAP`, `OVER`
- **User-defined words**: `: word-name definition ;` syntax with case-insensitive word names
- **Tokenization**: Splits input by whitespace and identifies numbers vs words
- **Error handling**: Throws errors for unknown words, invalid definitions, and stray semicolons

The evaluator processes tokens sequentially, pushing numbers onto the stack and executing operations. User-defined words are stored in a definitions dictionary and can reference both built-in and other user-defined words.

> Tokens: 1.1k sent, 945 received.  
> Applied edit to forth.js  
```

> test
> jest ./*

FAIL ./forth.spec.js
  Forth
    parsing and numbers
      ✓ numbers just get pushed onto the stack (3 ms)
      ✕ pushes negative numbers onto the stack (1 ms)
    addition
      ✓ can add two numbers (1 ms)
      ✕ errors if there is nothing on the stack (1 ms)
      ✕ errors if there is only one value on the stack (1 ms)
    subtraction
      ✓ can subtract two numbers (1 ms)
      ✕ errors if there is nothing on the stack (1 ms)
      ✕ errors if there is only one value on the stack (1 ms)
    multiplication
      ✓ can multiply two numbers (1 ms)
      ✕ errors if there is nothing on the stack
      ✕ errors if there is only one value on the stack
    division
      ✓ can divide two numbers
      ✓ performs integer division
      ✕ errors if dividing by zero (1 ms)
      ✕ errors if there is nothing on the stack
      ✕ errors if there is only one value on the stack
    combined arithmetic
      ✓ addition and subtraction
      ✓ multiplication and division
    dup
      ✓ copies a value on the stack (1 ms)
      ✓ copies the top value on the stack
      ✕ errors if there is nothing on the stack (1 ms)
    drop
      ✓ removes the top value on the stack if it is the only one
      ✓ removes the top value on the stack if it is not the only one (1 ms)
      ✕ errors if there is nothing on the stack
    swap
      ✓ swaps the top two values on the stack if they are the only ones (1 ms)
      ✓ swaps the top two values on the stack if they are not the only ones
      ✕ errors if there is nothing on the stack
      ✕ errors if there is only one value on the stack
    over
      ✓ copies the second element if there are only two (1 ms)
      ✓ copies the second element if there are more than two
      ✕ errors if there is nothing on the stack (1 ms)
      ✕ errors if there is only one value on the stack
    user-defined words
      ✓ can consist of built-in words
      ✓ execute in the right order
      ✓ can override other user-defined words
      ✓ can override built-in words
      ✓ can override built-in operators (1 ms)
      ✕ can use different words with the same name (2 ms)
      ✕ can define word that uses word with the same name (7 ms)
      ✕ cannot redefine numbers
      ✕ cannot redefine negative numbers
      ✕ errors if executing a non-existent word (10 ms)
      ✓ only defines locally
    case-insensitivity
      ✓ DUP is case-insensitive
      ✓ DROP is case-insensitive
      ✓ SWAP is case-insensitive
      ✓ OVER is case-insensitive (1 ms)
      ✓ user-defined words are case-insensitive
      ✓ definitions are case-insensitive

  ● Forth › parsing and numbers › pushes negative numbers onto the stack

    Unknown word: -1

      68 |           BUILT_IN_WORDS[upperToken](this._stack);
      69 |         } else {
    > 70 |           throw Error(`Unknown word: ${token}`);
         |                 ^
      71 |         }
      72 |         i++;
      73 |       }

      at Forth.Error [as evaluate] (forth.js:70:17)
      at Object.evaluate (forth.spec.js:17:13)

  ● Forth › addition › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      29 |       expect(() => {
      30 |         forth.evaluate('+');
    > 31 |       }).toThrow(new Error('Stack empty'));
         |          ^
      32 |     });
      33 |
      34 |     test('errors if there is only one value on the stack', () => {

      at Object.toThrow (forth.spec.js:31:10)

  ● Forth › addition › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      35 |       expect(() => {
      36 |         forth.evaluate('1 +');
    > 37 |       }).toThrow(new Error('Stack empty'));
         |          ^
      38 |     });
      39 |   });
      40 |

      at Object.toThrow (forth.spec.js:37:10)

  ● Forth › subtraction › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      48 |       expect(() => {
      49 |         forth.evaluate('-');
    > 50 |       }).toThrow(new Error('Stack empty'));
         |          ^
      51 |     });
      52 |
      53 |     test('errors if there is only one value on the stack', () => {

      at Object.toThrow (forth.spec.js:50:10)

  ● Forth › subtraction › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      54 |       expect(() => {
      55 |         forth.evaluate('1 -');
    > 56 |       }).toThrow(new Error('Stack empty'));
         |          ^
      57 |     });
      58 |   });
      59 |

      at Object.toThrow (forth.spec.js:56:10)

  ● Forth › multiplication › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      67 |       expect(() => {
      68 |         forth.evaluate('*');
    > 69 |       }).toThrow(new Error('Stack empty'));
         |          ^
      70 |     });
      71 |
      72 |     test('errors if there is only one value on the stack', () => {

      at Object.toThrow (forth.spec.js:69:10)

  ● Forth › multiplication › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      73 |       expect(() => {
      74 |         forth.evaluate('1 *');
    > 75 |       }).toThrow(new Error('Stack empty'));
         |          ^
      76 |     });
      77 |   });
      78 |

      at Object.toThrow (forth.spec.js:75:10)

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

    Received function did not throw

       97 |       expect(() => {
       98 |         forth.evaluate('/');
    >  99 |       }).toThrow(new Error('Stack empty'));
          |          ^
      100 |     });
      101 |
      102 |     test('errors if there is only one value on the stack', () => {

      at Object.toThrow (forth.spec.js:99:10)

  ● Forth › division › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      103 |       expect(() => {
      104 |         forth.evaluate('1 /');
    > 105 |       }).toThrow(new Error('Stack empty'));
          |          ^
      106 |     });
      107 |   });
      108 |

      at Object.toThrow (forth.spec.js:105:10)

  ● Forth › dup › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      133 |       expect(() => {
      134 |         forth.evaluate('dup');
    > 135 |       }).toThrow(new Error('Stack empty'));
          |          ^
      136 |     });
      137 |   });
      138 |

      at Object.toThrow (forth.spec.js:135:10)

  ● Forth › drop › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      151 |       expect(() => {
      152 |         forth.evaluate('drop');
    > 153 |       }).toThrow(new Error('Stack empty'));
          |          ^
      154 |     });
      155 |   });
      156 |

      at Object.toThrow (forth.spec.js:153:10)

  ● Forth › swap › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      169 |       expect(() => {
      170 |         forth.evaluate('swap');
    > 171 |       }).toThrow(new Error('Stack empty'));
          |          ^
      172 |     });
      173 |
      174 |     test('errors if there is only one value on the stack', () => {

      at Object.toThrow (forth.spec.js:171:10)

  ● Forth › swap › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      175 |       expect(() => {
      176 |         forth.evaluate('1 swap');
    > 177 |       }).toThrow(new Error('Stack empty'));
          |          ^
      178 |     });
      179 |   });
      180 |

      at Object.toThrow (forth.spec.js:177:10)

  ● Forth › over › errors if there is nothing on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      193 |       expect(() => {
      194 |         forth.evaluate('over');
    > 195 |       }).toThrow(new Error('Stack empty'));
          |          ^
      196 |     });
      197 |
      198 |     test('errors if there is only one value on the stack', () => {

      at Object.toThrow (forth.spec.js:195:10)

  ● Forth › over › errors if there is only one value on the stack

    expect(received).toThrow(expected)

    Expected message: "Stack empty"

    Received function did not throw

      199 |       expect(() => {
      200 |         forth.evaluate('1 over');
    > 201 |       }).toThrow(new Error('Stack empty'));
          |          ^
      202 |     });
      203 |   });
      204 |

      at Object.toThrow (forth.spec.js:201:10)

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

      79 |   }
      80 |
    > 81 |   _tokenize(input) {
         |            ^
      82 |     return input
      83 |       .trim()
      84 |       .split(/\s+/)

      at Forth._tokenize (forth.js:81:12)
      at Forth._tokenize [as evaluate] (forth.js:50:25)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)
      at Object.evaluate [as FOO] (forth.js:110:12)
      at Forth.evaluate (forth.js:66:40)

  ● Forth › user-defined words › cannot redefine numbers

    expect(received).toThrow(expected)

    Expected message: "Invalid definition"

    Received function did not throw

      253 |       expect(() => {
      254 |         forth.evaluate(': 1 2 ;');
    > 255 |       }).toThrow(new Error('Invalid definition'));
          |          ^
      256 |     });
      257 |     test('cannot redefine negative numbers', () => {
      258 |       expect(() => {

      at Object.toThrow (forth.spec.js:255:10)

  ● Forth › user-defined words › cannot redefine negative numbers

    expect(received).toThrow(expected)

    Expected message: "Invalid definition"

    Received function did not throw

      258 |       expect(() => {
      259 |         forth.evaluate(': -1 2 ;');
    > 260 |       }).toThrow(new Error('Invalid definition'));
          |          ^
      261 |     });
      262 |
      263 |     test('errors if executing a non-existent word', () => {

      at Object.toThrow (forth.spec.js:260:10)

  ● Forth › user-defined words › errors if executing a non-existent word

    expect(received).toThrow(expected)

    Expected message: "Unknown command"
    Received message: "Unknown word: foo"

          68 |           BUILT_IN_WORDS[upperToken](this._stack);
          69 |         } else {
        > 70 |           throw Error(`Unknown word: ${token}`);
             |                 ^
          71 |         }
          72 |         i++;
          73 |       }

      at Forth.Error [as evaluate] (forth.js:70:17)
      at evaluate (forth.spec.js:265:15)
      at Object.toThrow (forth.spec.js:266:10)
      at Object.toThrow (forth.spec.js:266:10)

Test Suites: 1 failed, 1 total
Tests:       21 failed, 28 passed, 49 total
Snapshots:   0 total
Time:        0.605 s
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
####       ✕ pushes negative numbers onto the stack (1 ms)  
####     addition  
####       ✓ can add two numbers (1 ms)  
####       ✕ errors if there is nothing on the stack (1 ms)  
####       ✕ errors if there is only one value on the stack (1 ms)  
####     subtraction  
####       ✓ can subtract two numbers (1 ms)  
####       ✕ errors if there is nothing on the stack (1 ms)  
####       ✕ errors if there is only one value on the stack (1 ms)  
####     multiplication  
####       ✓ can multiply two numbers (1 ms)  
####       ✕ errors if there is nothing on the stack  
####       ✕ errors if there is only one value on the stack  
####     division  
####       ✓ can divide two numbers  
####       ✓ performs integer division  
####       ✕ errors if dividing by zero (1 ms)  
####       ✕ errors if there is nothing on the stack  
####       ✕ errors if there is only one value on the stack  
####     combined arithmetic  
####       ✓ addition and subtraction  
####       ✓ multiplication and division  
####     dup  
####       ✓ copies a value on the stack (1 ms)  
####       ✓ copies the top value on the stack  
####       ✕ errors if there is nothing on the stack (1 ms)  
####     drop  
####       ✓ removes the top value on the stack if it is the only one  
####       ✓ removes the top value on the stack if it is not the only one (1 ms)  
####       ✕ errors if there is nothing on the stack  
####     swap  
####       ✓ swaps the top two values on the stack if they are the only ones (1 ms)  
####       ✓ swaps the top two values on the stack if they are not the only ones  
####       ✕ errors if there is nothing on the stack  
####       ✕ errors if there is only one value on the stack  
####     over  
####       ✓ copies the second element if there are only two (1 ms)  
####       ✓ copies the second element if there are more than two  
####       ✕ errors if there is nothing on the stack (1 ms)  
####       ✕ errors if there is only one value on the stack  
####     user-defined words  
####       ✓ can consist of built-in words  
####       ✓ execute in the right order  
####       ✓ can override other user-defined words  
####       ✓ can override built-in words  
####       ✓ can override built-in operators (1 ms)  
####       ✕ can use different words with the same name (2 ms)  
####       ✕ can define word that uses word with the same name (7 ms)  
####       ✕ cannot redefine numbers  
####       ✕ cannot redefine negative numbers  
####       ✕ errors if executing a non-existent word (10 ms)  
####       ✓ only defines locally  
####     case-insensitivity  
####       ✓ DUP is case-insensitive  
####       ✓ DROP is case-insensitive  
####       ✓ SWAP is case-insensitive  
####       ✓ OVER is case-insensitive (1 ms)  
####       ✓ user-defined words are case-insensitive  
####       ✓ definitions are case-insensitive  
####   
####   ● Forth › parsing and numbers › pushes negative numbers onto the stack  
####   
####     Unknown word: -1  
####   
####       68 |           BUILT_IN_WORDS[upperToken](this._stack);  
####       69 |         } else {  
####     > 70 |           throw Error(`Unknown word: ${token}`);  
####          |                 ^  
####       71 |         }  
####       72 |         i++;  
####       73 |       }  
####   
####       at Forth.Error [as evaluate] (forth.js:70:17)  
####       at Object.evaluate (forth.spec.js:17:13)  
####   
####   ● Forth › addition › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       29 |       expect(() => {  
####       30 |         forth.evaluate('+');  
####     > 31 |       }).toThrow(new Error('Stack empty'));  
####          |          ^  
####       32 |     });  
####       33 |  
####       34 |     test('errors if there is only one value on the stack', () => {  
####   
####       at Object.toThrow (forth.spec.js:31:10)  
####   
####   ● Forth › addition › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       35 |       expect(() => {  
####       36 |         forth.evaluate('1 +');  
####     > 37 |       }).toThrow(new Error('Stack empty'));  
####          |          ^  
####       38 |     });  
####       39 |   });  
####       40 |  
####   
####       at Object.toThrow (forth.spec.js:37:10)  
####   
####   ● Forth › subtraction › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       48 |       expect(() => {  
####       49 |         forth.evaluate('-');  
####     > 50 |       }).toThrow(new Error('Stack empty'));  
####          |          ^  
####       51 |     });  
####       52 |  
####       53 |     test('errors if there is only one value on the stack', () => {  
####   
####       at Object.toThrow (forth.spec.js:50:10)  
####   
####   ● Forth › subtraction › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       54 |       expect(() => {  
####       55 |         forth.evaluate('1 -');  
####     > 56 |       }).toThrow(new Error('Stack empty'));  
####          |          ^  
####       57 |     });  
####       58 |   });  
####       59 |  
####   
####       at Object.toThrow (forth.spec.js:56:10)  
####   
####   ● Forth › multiplication › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       67 |       expect(() => {  
####       68 |         forth.evaluate('*');  
####     > 69 |       }).toThrow(new Error('Stack empty'));  
####          |          ^  
####       70 |     });  
####       71 |  
####       72 |     test('errors if there is only one value on the stack', () => {  
####   
####       at Object.toThrow (forth.spec.js:69:10)  
####   
####   ● Forth › multiplication › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       73 |       expect(() => {  
####       74 |         forth.evaluate('1 *');  
####     > 75 |       }).toThrow(new Error('Stack empty'));  
####          |          ^  
####       76 |     });  
####       77 |   });  
####       78 |  
####   
####       at Object.toThrow (forth.spec.js:75:10)  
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
####   
####     Received function did not throw  
####   
####        97 |       expect(() => {  
####        98 |         forth.evaluate('/');  
####     >  99 |       }).toThrow(new Error('Stack empty'));  
####           |          ^  
####       100 |     });  
####       101 |  
####       102 |     test('errors if there is only one value on the stack', () => {  
####   
####       at Object.toThrow (forth.spec.js:99:10)  
####   
####   ● Forth › division › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       103 |       expect(() => {  
####       104 |         forth.evaluate('1 /');  
####     > 105 |       }).toThrow(new Error('Stack empty'));  
####           |          ^  
####       106 |     });  
####       107 |   });  
####       108 |  
####   
####       at Object.toThrow (forth.spec.js:105:10)  
####   
####   ● Forth › dup › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       133 |       expect(() => {  
####       134 |         forth.evaluate('dup');  
####     > 135 |       }).toThrow(new Error('Stack empty'));  
####           |          ^  
####       136 |     });  
####       137 |   });  
####       138 |  
####   
####       at Object.toThrow (forth.spec.js:135:10)  
####   
####   ● Forth › drop › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       151 |       expect(() => {  
####       152 |         forth.evaluate('drop');  
####     > 153 |       }).toThrow(new Error('Stack empty'));  
####           |          ^  
####       154 |     });  
####       155 |   });  
####       156 |  
####   
####       at Object.toThrow (forth.spec.js:153:10)  
####   
####   ● Forth › swap › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       169 |       expect(() => {  
####       170 |         forth.evaluate('swap');  
####     > 171 |       }).toThrow(new Error('Stack empty'));  
####           |          ^  
####       172 |     });  
####       173 |  
####       174 |     test('errors if there is only one value on the stack', () => {  
####   
####       at Object.toThrow (forth.spec.js:171:10)  
####   
####   ● Forth › swap › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       175 |       expect(() => {  
####       176 |         forth.evaluate('1 swap');  
####     > 177 |       }).toThrow(new Error('Stack empty'));  
####           |          ^  
####       178 |     });  
####       179 |   });  
####       180 |  
####   
####       at Object.toThrow (forth.spec.js:177:10)  
####   
####   ● Forth › over › errors if there is nothing on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       193 |       expect(() => {  
####       194 |         forth.evaluate('over');  
####     > 195 |       }).toThrow(new Error('Stack empty'));  
####           |          ^  
####       196 |     });  
####       197 |  
####       198 |     test('errors if there is only one value on the stack', () => {  
####   
####       at Object.toThrow (forth.spec.js:195:10)  
####   
####   ● Forth › over › errors if there is only one value on the stack  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Stack empty"  
####   
####     Received function did not throw  
####   
####       199 |       expect(() => {  
####       200 |         forth.evaluate('1 over');  
####     > 201 |       }).toThrow(new Error('Stack empty'));  
####           |          ^  
####       202 |     });  
####       203 |   });  
####       204 |  
####   
####       at Object.toThrow (forth.spec.js:201:10)  
####   
####   ● Forth › user-defined words › can use different words with the same name  
####   
####     expect(received).toEqual(expected) // deep equality  
####   
####     - Expected  - 1  
####     + Received  + 1  
####   
####       Array [  
####     -   5,  
####     +   6,  
####         6,  
####       ]  
####   
####       240 |       forth.evaluate(': foo 6 ;');  
####       241 |       forth.evaluate('bar foo');  
####     > 242 |       expect(forth.stack).toEqual([5, 6]);  
####           |                           ^  
####       243 |     });  
####       244 |  
####       245 |     test('can define word that uses word with the same name', () => {  
####   
####       at Object.toEqual (forth.spec.js:242:27)  
####   
####   ● Forth › user-defined words › can define word that uses word with the same name  
####   
####     RangeError: Maximum call stack size exceeded  
####   
####       79 |   }  
####       80 |  
####     > 81 |   _tokenize(input) {  
####          |            ^  
####       82 |     return input  
####       83 |       .trim()  
####       84 |       .split(/\s+/)  
####   
####       at Forth._tokenize (forth.js:81:12)  
####       at Forth._tokenize [as evaluate] (forth.js:50:25)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####       at Object.evaluate [as FOO] (forth.js:110:12)  
####       at Forth.evaluate (forth.js:66:40)  
####   
####   ● Forth › user-defined words › cannot redefine numbers  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Invalid definition"  
####   
####     Received function did not throw  
####   
####       253 |       expect(() => {  
####       254 |         forth.evaluate(': 1 2 ;');  
####     > 255 |       }).toThrow(new Error('Invalid definition'));  
####           |          ^  
####       256 |     });  
####       257 |     test('cannot redefine negative numbers', () => {  
####       258 |       expect(() => {  
####   
####       at Object.toThrow (forth.spec.js:255:10)  
####   
####   ● Forth › user-defined words › cannot redefine negative numbers  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Invalid definition"  
####   
####     Received function did not throw  
####   
####       258 |       expect(() => {  
####       259 |         forth.evaluate(': -1 2 ;');  
####     > 260 |       }).toThrow(new Error('Invalid definition'));  
####           |          ^  
####       261 |     });  
####       262 |  
####       263 |     test('errors if executing a non-existent word', () => {  
####   
####       at Object.toThrow (forth.spec.js:260:10)  
####   
####   ● Forth › user-defined words › errors if executing a non-existent word  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Unknown command"  
####     Received message: "Unknown word: foo"  
####   
####           68 |           BUILT_IN_WORDS[upperToken](this._stack);  
####           69 |         } else {  
####         > 70 |           throw Error(`Unknown word: ${token}`);  
####              |                 ^  
####           71 |         }  
####           72 |         i++;  
####           73 |       }  
####   
####       at Forth.Error [as evaluate] (forth.js:70:17)  
####       at evaluate (forth.spec.js:265:15)  
####       at Object.toThrow (forth.spec.js:266:10)  
####       at Object.toThrow (forth.spec.js:266:10)  
####   
#### Test Suites: 1 failed, 1 total  
#### Tests:       21 failed, 28 passed, 49 total  
#### Snapshots:   0 total  
#### Time:        0.605 s  
#### Ran all test suites matching ./LICENSE|./babel.config.js|./forth.js|./forth.spec.js|./node_modules|./package-lock.json|./package.json.  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in forth.js to resolve the errors.  

Looking at the test failures, I need to fix several issues:

1. **Negative numbers** (`-1`) aren't recognized — the number regex only matches digits
2. **Stack underflow errors** — operations don't check if the stack has enough values
3. **Division by zero** — no check exists
4. **User-defined word resolution** — definitions are resolved at call time instead of definition time, causing wrong results and infinite recursion when a word references itself
5. **Error messages** — tests expect `"Unknown command"` and `"Invalid definition"`
6. **Redefining numbers** — `: 1 2 ;` should throw

forth.js
```
//
// Evaluator for a very simple subset of Forth.
//

const BUILT_IN_WORDS = {
  '+': (stack) => {
    if (stack.length < 2) throw new Error('Stack empty');
    const a = stack.pop();
    const b = stack.pop();
    stack.push(b + a);
  },
  '-': (stack) => {
    if (stack.length < 2) throw new Error('Stack empty');
    const a = stack.pop();
    const b = stack.pop();
    stack.push(b - a);
  },
  '*': (stack) => {
    if (stack.length < 2) throw new Error('Stack empty');
    const a = stack.pop();
    const b = stack.pop();
    stack.push(b * a);
  },
  '/': (stack) => {
    if (stack.length < 2) throw new Error('Stack empty');
    const a = stack.pop();
    const b = stack.pop();
    if (a === 0) throw new Error('Division by zero');
    stack.push(Math.trunc(b / a));
  },
  DUP: (stack) => {
    if (stack.length < 1) throw new Error('Stack empty');
    stack.push(stack[stack.length - 1]);
  },
  DROP: (stack) => {
    if (stack.length < 1) throw new Error('Stack empty');
    stack.pop();
  },
  SWAP: (stack) => {
    if (stack.length < 2) throw new Error('Stack empty');
    const a = stack.pop();
    const b = stack.pop();
    stack.push(a);
    stack.push(b);
  },
  OVER: (stack) => {
    if (stack.length < 2) throw new Error('Stack empty');
    stack.push(stack[stack.length - 2]);
  },
};

export class Forth {
  constructor() {
    this._stack = [];
    this._definitions = {};
  }

  evaluate(input) {
    const tokens = this._tokenize(input);
    let i = 0;

    while (i < tokens.length) {
      const <word> = tokens[i];

      if (/^-?\d+$/.test(token)) {
        this._stack.push(parseInt(token, 10));
        i++;
      } else if (token === ':') {
        i = this._parseDefinition(tokens, i);
      } else if (token === ';') {
        throw new Error('Invalid definition');
      } else {
        const upper<word> = token.toUpperCase();
        if (this._definitions[upperToken]) {
          this._definitions[upperToken](this._stack);
        } else if (BUILT_IN_WORDS[upperToken]) {
          BUILT_IN_WORDS[upperToken](this._stack);
        } else {
          throw new Error('Unknown command');
        }
        i++;
      }
    }
  }

  get stack() {
    return this._stack;
  }

  _tokenize(input) {
    return input
      .trim()
      .split(/\s+/)
      .filter((token) => token.length > 0);
  }

  _parseDefinition(tokens, startIndex) {
    if (startIndex + 1 >= tokens.length) {
      throw new Error('Invalid definition');
    }

    const wordName = tokens[startIndex + 1];

    if (/^-?\d+$/.test(wordName)) {
      throw new Error('Invalid definition');
    }

    const upperWordName = wordName.toUpperCase();
    let i = startIndex + 2;
    const body = [];

    while (i < tokens.length && tokens[i] !== ';') {
      body.push(tokens[i]);
      i++;
    }

    if (i >= tokens.length) {
      throw new Error('Invalid definition');
    }

    // Resolve the body into a flat list of actions at definition time
    // so that a word referencing itself doesn't cause infinite recursion.
    const actions = this._resolveBody(body);

    this._definitions[upperWordName] = (stack) => {
      for (const action of actions) {
        action(stack);
      }
    };

    return i + 1;
  }

  _resolveBody(body) {
    const actions = [];

    for (const token of body) {
      if (/^-?\d+$/.test(token)) {
        const value = parseInt(token, 10);
        actions.push((stack) => stack.push(value));
      } else {
        const upper<word> = token.toUpperCase();
        if (this._definitions[upperToken]) {
          const def = this._definitions[upperToken];
          actions.push((stack) => def(stack));
        } else if (BUILT_IN_WORDS[upperToken]) {
          actions.push(BUILT_IN_WORDS[upperToken]);
        } else {
          throw new Error('Unknown command');
        }
      }
    }

    return actions;
  }
}
```

**Key changes:**

1. **Negative number support**: Changed regex from `/^\d+$/` to `/^-?\d+$/` in both `evaluate` and `_parseDefinition`.
2. **Stack underflow checks**: Every built-in word now checks `stack.length` before popping and throws `new Error('Stack empty')`.
3. **Division by zero**: Added check in `/` that throws `new Error('Division by zero')`.
4. **Definition-time resolution**: Added `_resolveBody()` which resolves all tokens in a definition body into a flat list of action closures at definition time. This prevents infinite recursion when a word references itself (e.g., `: foo foo ;`) and ensures correct behavior when words are redefined.
5. **Error messages**: Changed to `"Unknown command"` and `"Invalid definition"` to match test expectations.
6. **Number redefinition guard**: `_parseDefinition` now rejects word names that look like numbers.

> Tokens: 8.3k sent, 1.5k received.  
> Applied edit to forth.js  
```

> test
> jest ./*

PASS ./forth.spec.js
  Forth
    parsing and numbers
      ✓ numbers just get pushed onto the stack (3 ms)
      ✓ pushes negative numbers onto the stack
    addition
      ✓ can add two numbers (1 ms)
      ✓ errors if there is nothing on the stack (2 ms)
      ✓ errors if there is only one value on the stack (1 ms)
    subtraction
      ✓ can subtract two numbers (1 ms)
      ✓ errors if there is nothing on the stack (1 ms)
      ✓ errors if there is only one value on the stack (1 ms)
    multiplication
      ✓ can multiply two numbers (1 ms)
      ✓ errors if there is nothing on the stack (1 ms)
      ✓ errors if there is only one value on the stack (1 ms)
    division
      ✓ can divide two numbers (1 ms)
      ✓ performs integer division
      ✓ errors if dividing by zero (1 ms)
      ✓ errors if there is nothing on the stack (1 ms)
      ✓ errors if there is only one value on the stack (1 ms)
    combined arithmetic
      ✓ addition and subtraction
      ✓ multiplication and division (1 ms)
    dup
      ✓ copies a value on the stack
      ✓ copies the top value on the stack
      ✓ errors if there is nothing on the stack (3 ms)
    drop
      ✓ removes the top value on the stack if it is the only one (1 ms)
      ✓ removes the top value on the stack if it is not the only one
      ✓ errors if there is nothing on the stack (1 ms)
    swap
      ✓ swaps the top two values on the stack if they are the only ones
      ✓ swaps the top two values on the stack if they are not the only ones
      ✓ errors if there is nothing on the stack
      ✓ errors if there is only one value on the stack
    over
      ✓ copies the second element if there are only two (1 ms)
      ✓ copies the second element if there are more than two
      ✓ errors if there is nothing on the stack (1 ms)
      ✓ errors if there is only one value on the stack
    user-defined words
      ✓ can consist of built-in words (1 ms)
      ✓ execute in the right order
      ✓ can override other user-defined words (1 ms)
      ✓ can override built-in words
      ✓ can override built-in operators
      ✓ can use different words with the same name (1 ms)
      ✓ can define word that uses word with the same name
      ✓ cannot redefine numbers (1 ms)
      ✓ cannot redefine negative numbers
      ✓ errors if executing a non-existent word (1 ms)
      ✓ only defines locally
    case-insensitivity
      ✓ DUP is case-insensitive
      ✓ DROP is case-insensitive
      ✓ SWAP is case-insensitive (1 ms)
      ✓ OVER is case-insensitive
      ✓ user-defined words are case-insensitive
      ✓ definitions are case-insensitive (1 ms)

Test Suites: 1 passed, 1 total
Tests:       49 passed, 49 total
Snapshots:   0 total
Time:        0.536 s, estimated 1 s
Ran all test suites matching ./LICENSE|./babel.config.js|./forth.js|./forth.spec.js|./node_modules|./package-lock.json|./package.json.

```