
# aider chat started at 2026-12-07 01:30:28

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-vulkan with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added wordy.js to the chat.  

#### # Instructions  
####   
#### Parse and evaluate simple math word problems returning the answer as an integer.  
####   
#### ## Iteration 0 — Numbers  
####   
#### Problems with no operations simply evaluate to the number given.  
####   
#### > What is 5?  
####   
#### Evaluates to 5.  
####   
#### ## Iteration 1 — Addition  
####   
#### Add two numbers together.  
####   
#### > What is 5 plus 13?  
####   
#### Evaluates to 18.  
####   
#### Handle large numbers and negative numbers.  
####   
#### ## Iteration 2 — Subtraction, Multiplication and Division  
####   
#### Now, perform the other three operations.  
####   
#### > What is 7 minus 5?  
####   
#### 2  
####   
#### > What is 6 multiplied by 4?  
####   
#### 24  
####   
#### > What is 25 divided by 5?  
####   
#### 5  
####   
#### ## Iteration 3 — Multiple Operations  
####   
#### Handle a set of operations, in sequence.  
####   
#### Since these are verbal word problems, evaluate the expression from left-to-right, _ignoring the typical order of operations._  
####   
#### > What is 5 plus 13 plus 6?  
####   
#### 24  
####   
#### > What is 3 plus 2 multiplied by 3?  
####   
#### 15 (i.e. not 9)  
####   
#### ## Iteration 4 — Errors  
####   
#### The parser should reject:  
####   
#### - Unsupported operations ("What is 52 cubed?")  
#### - Non-math questions ("Who is the President of the United States")  
#### - Word problems with invalid syntax ("What is 1 plus plus 2?")  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: wordy.js  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

wordy.js
```
//
// This is only a SKELETON file for the 'Wordy' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

const OPERATIONS = {
  plus: (a, b) => a + b,
  minus: (a, b) => a - b,
  multiplied: (a, b) => a * b,
  divided: (a, b) => a / b,
};

export const answer = (question) => {
  const match = question.match(/^What is (.+)\?$/);
  if (!match) {
    throw new Error('Invalid question');
  }

  const tokens = match[1].trim().split(/\s+/);

  if (tokens.length === 1) {
    const num = Number(tokens[0]);
    if (Number.isNaN(num)) {
      throw new Error('Invalid number');
    }
    return num;
  }

  if (tokens.length < 3 || tokens.length % 2 === 0) {
    throw new Error('Invalid syntax');
  }

  let result = Number(tokens[0]);
  if (Number.isNaN(result)) {
    throw new Error('Invalid number');
  }

  for (let i = 1; i < tokens.length; i += 2) {
    const op = tokens[i];
    const operand = Number(tokens[i + 1]);

    if (!OPERATIONS[op]) {
      throw new Error('Unsupported operation');
    }

    if (Number.isNaN(operand)) {
      throw new Error('Invalid number');
    }

    result = OPERATIONS[op](result, operand);
  }

  return result;
};
```

**Explanation of changes:**

- **Iteration 0:** A single number like `"What is 5?"` is parsed and returned directly.
- **Iteration 1:** `"plus"` is supported for addition, including large and negative numbers.
- **Iteration 2:** `"minus"`, `"multiplied"`, and `"divided"` are all supported.
- **Iteration 3:** Multiple operations are evaluated **left-to-right** (ignoring standard order of operations).
- **Iteration 4:** The function throws an error for:
  - Unsupported operations (e.g., `"cubed"`)
  - Non-math questions (doesn't match `"What is ...?"`)
  - Invalid syntax (e.g., `"1 plus plus 2"`)

> Tokens: 1.1k sent, 557 received.  
> Applied edit to wordy.js  
```

> test
> jest ./*

FAIL ./wordy.spec.js
  Wordy
    ✓ just a number (2 ms)
    ✓ addition (1 ms)
    ✓ more addition
    ✓ addition with negative numbers
    ✓ large addition (1 ms)
    ✓ subtraction
    ✕ multiplication (1 ms)
    ✕ division (1 ms)
    ✓ multiple additions (1 ms)
    ✓ addition and subtraction (1 ms)
    ✓ multiple subtraction (1 ms)
    ✓ subtraction then addition (1 ms)
    ✕ multiple multiplication
    ✕ addition and multiplication
    ✕ multiple division
    ✕ unknown operation (13 ms)
    ✕ Non math question (1 ms)
    ✕ reject problem missing an operand (1 ms)
    ✕ reject problem with no operands or operators (2 ms)
    ✕ reject two operations in a row (1 ms)
    ✕ reject two numbers in a row (1 ms)
    ✕ reject postfix notation (2 ms)
    ✕ reject prefix notation (1 ms)

  ● Wordy › multiplication

    Invalid syntax

      28 |
      29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
    > 30 |     throw new Error('Invalid syntax');
         |           ^
      31 |   }
      32 |
      33 |   let result = Number(tokens[0]);

      at answer (wordy.js:30:11)
      at Object.<anonymous> (wordy.spec.js:29:18)

  ● Wordy › division

    Invalid syntax

      28 |
      29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
    > 30 |     throw new Error('Invalid syntax');
         |           ^
      31 |   }
      32 |
      33 |   let result = Number(tokens[0]);

      at answer (wordy.js:30:11)
      at Object.<anonymous> (wordy.spec.js:33:18)

  ● Wordy › multiple multiplication

    Invalid number

      45 |
      46 |     if (Number.isNaN(operand)) {
    > 47 |       throw new Error('Invalid number');
         |             ^
      48 |     }
      49 |
      50 |     result = OPERATIONS[op](result, operand);

      at answer (wordy.js:47:13)
      at Object.<anonymous> (wordy.spec.js:53:18)

  ● Wordy › addition and multiplication

    Invalid syntax

      28 |
      29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
    > 30 |     throw new Error('Invalid syntax');
         |           ^
      31 |   }
      32 |
      33 |   let result = Number(tokens[0]);

      at answer (wordy.js:30:11)
      at Object.<anonymous> (wordy.spec.js:57:18)

  ● Wordy › multiple division

    Invalid number

      45 |
      46 |     if (Number.isNaN(operand)) {
    > 47 |       throw new Error('Invalid number');
         |             ^
      48 |     }
      49 |
      50 |     result = OPERATIONS[op](result, operand);

      at answer (wordy.js:47:13)
      at Object.<anonymous> (wordy.spec.js:61:18)

  ● Wordy › unknown operation

    expect(received).toThrow(expected)

    Expected message: "Unknown operation"
    Received message: "Invalid syntax"

          28 |
          29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
        > 30 |     throw new Error('Invalid syntax');
             |           ^
          31 |   }
          32 |
          33 |   let result = Number(tokens[0]);

      at answer (wordy.js:30:11)
      at wordy.spec.js:65:24
      at Object.toThrow (wordy.spec.js:65:47)
      at Object.toThrow (wordy.spec.js:65:47)

  ● Wordy › Non math question

    expect(received).toThrow(expected)

    Expected message: "Unknown operation"
    Received message: "Invalid question"

          14 |   const match = question.match(/^What is (.+)\?$/);
          15 |   if (!match) {
        > 16 |     throw new Error('Invalid question');
             |           ^
          17 |   }
          18 |
          19 |   const tokens = match[1].trim().split(/\s+/);

      at answer (wordy.js:16:11)
      at wordy.spec.js:71:24
      at Object.toThrow (wordy.spec.js:71:72)
      at Object.toThrow (wordy.spec.js:71:72)

  ● Wordy › reject problem missing an operand

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid syntax"

          28 |
          29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
        > 30 |     throw new Error('Invalid syntax');
             |           ^
          31 |   }
          32 |
          33 |   let result = Number(tokens[0]);

      at answer (wordy.js:30:11)
      at wordy.spec.js:77:24
      at Object.toThrow (wordy.spec.js:77:45)
      at Object.toThrow (wordy.spec.js:77:45)

  ● Wordy › reject problem with no operands or operators

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid question"

          14 |   const match = question.match(/^What is (.+)\?$/);
          15 |   if (!match) {
        > 16 |     throw new Error('Invalid question');
             |           ^
          17 |   }
          18 |
          19 |   const tokens = match[1].trim().split(/\s+/);

      at answer (wordy.js:16:11)
      at wordy.spec.js:81:24
      at Object.toThrow (wordy.spec.js:81:38)
      at Object.toThrow (wordy.spec.js:81:38)

  ● Wordy › reject two operations in a row

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid syntax"

          28 |
          29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
        > 30 |     throw new Error('Invalid syntax');
             |           ^
          31 |   }
          32 |
          33 |   let result = Number(tokens[0]);

      at answer (wordy.js:30:11)
      at wordy.spec.js:85:24
      at Object.toThrow (wordy.spec.js:85:52)
      at Object.toThrow (wordy.spec.js:85:52)

  ● Wordy › reject two numbers in a row

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid syntax"

          28 |
          29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
        > 30 |     throw new Error('Invalid syntax');
             |           ^
          31 |   }
          32 |
          33 |   let result = Number(tokens[0]);

      at answer (wordy.js:30:11)
      at wordy.spec.js:91:24
      at Object.toThrow (wordy.spec.js:91:49)
      at Object.toThrow (wordy.spec.js:91:49)

  ● Wordy › reject postfix notation

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Unsupported operation"

          41 |
          42 |     if (!OPERATIONS[op]) {
        > 43 |       throw new Error('Unsupported operation');
             |             ^
          44 |     }
          45 |
          46 |     if (Number.isNaN(operand)) {

      at answer (wordy.js:43:13)
      at wordy.spec.js:97:24
      at Object.toThrow (wordy.spec.js:97:47)
      at Object.toThrow (wordy.spec.js:97:47)

  ● Wordy › reject prefix notation

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid number"

          33 |   let result = Number(tokens[0]);
          34 |   if (Number.isNaN(result)) {
        > 35 |     throw new Error('Invalid number');
             |           ^
          36 |   }
          37 |
          38 |   for (let i = 1; i < tokens.length; i += 2) {

      at answer (wordy.js:35:11)
      at wordy.spec.js:103:24
      at Object.toThrow (wordy.spec.js:103:47)
      at Object.toThrow (wordy.spec.js:103:47)

Test Suites: 1 failed, 1 total
Tests:       13 failed, 10 passed, 23 total
Snapshots:   0 total
Time:        0.551 s
Ran all test suites matching ./LICENSE|./babel.config.js|./node_modules|./package-lock.json|./package.json|./wordy.js|./wordy.spec.js.

```
####   
#### > test  
#### > jest ./*  
####   
#### FAIL ./wordy.spec.js  
####   Wordy  
####     ✓ just a number (2 ms)  
####     ✓ addition (1 ms)  
####     ✓ more addition  
####     ✓ addition with negative numbers  
####     ✓ large addition (1 ms)  
####     ✓ subtraction  
####     ✕ multiplication (1 ms)  
####     ✕ division (1 ms)  
####     ✓ multiple additions (1 ms)  
####     ✓ addition and subtraction (1 ms)  
####     ✓ multiple subtraction (1 ms)  
####     ✓ subtraction then addition (1 ms)  
####     ✕ multiple multiplication  
####     ✕ addition and multiplication  
####     ✕ multiple division  
####     ✕ unknown operation (13 ms)  
####     ✕ Non math question (1 ms)  
####     ✕ reject problem missing an operand (1 ms)  
####     ✕ reject problem with no operands or operators (2 ms)  
####     ✕ reject two operations in a row (1 ms)  
####     ✕ reject two numbers in a row (1 ms)  
####     ✕ reject postfix notation (2 ms)  
####     ✕ reject prefix notation (1 ms)  
####   
####   ● Wordy › multiplication  
####   
####     Invalid syntax  
####   
####       28 |  
####       29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####     > 30 |     throw new Error('Invalid syntax');  
####          |           ^  
####       31 |   }  
####       32 |  
####       33 |   let result = Number(tokens[0]);  
####   
####       at answer (wordy.js:30:11)  
####       at Object.<anonymous> (wordy.spec.js:29:18)  
####   
####   ● Wordy › division  
####   
####     Invalid syntax  
####   
####       28 |  
####       29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####     > 30 |     throw new Error('Invalid syntax');  
####          |           ^  
####       31 |   }  
####       32 |  
####       33 |   let result = Number(tokens[0]);  
####   
####       at answer (wordy.js:30:11)  
####       at Object.<anonymous> (wordy.spec.js:33:18)  
####   
####   ● Wordy › multiple multiplication  
####   
####     Invalid number  
####   
####       45 |  
####       46 |     if (Number.isNaN(operand)) {  
####     > 47 |       throw new Error('Invalid number');  
####          |             ^  
####       48 |     }  
####       49 |  
####       50 |     result = OPERATIONS[op](result, operand);  
####   
####       at answer (wordy.js:47:13)  
####       at Object.<anonymous> (wordy.spec.js:53:18)  
####   
####   ● Wordy › addition and multiplication  
####   
####     Invalid syntax  
####   
####       28 |  
####       29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####     > 30 |     throw new Error('Invalid syntax');  
####          |           ^  
####       31 |   }  
####       32 |  
####       33 |   let result = Number(tokens[0]);  
####   
####       at answer (wordy.js:30:11)  
####       at Object.<anonymous> (wordy.spec.js:57:18)  
####   
####   ● Wordy › multiple division  
####   
####     Invalid number  
####   
####       45 |  
####       46 |     if (Number.isNaN(operand)) {  
####     > 47 |       throw new Error('Invalid number');  
####          |             ^  
####       48 |     }  
####       49 |  
####       50 |     result = OPERATIONS[op](result, operand);  
####   
####       at answer (wordy.js:47:13)  
####       at Object.<anonymous> (wordy.spec.js:61:18)  
####   
####   ● Wordy › unknown operation  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Unknown operation"  
####     Received message: "Invalid syntax"  
####   
####           28 |  
####           29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####         > 30 |     throw new Error('Invalid syntax');  
####              |           ^  
####           31 |   }  
####           32 |  
####           33 |   let result = Number(tokens[0]);  
####   
####       at answer (wordy.js:30:11)  
####       at wordy.spec.js:65:24  
####       at Object.toThrow (wordy.spec.js:65:47)  
####       at Object.toThrow (wordy.spec.js:65:47)  
####   
####   ● Wordy › Non math question  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Unknown operation"  
####     Received message: "Invalid question"  
####   
####           14 |   const match = question.match(/^What is (.+)\?$/);  
####           15 |   if (!match) {  
####         > 16 |     throw new Error('Invalid question');  
####              |           ^  
####           17 |   }  
####           18 |  
####           19 |   const tokens = match[1].trim().split(/\s+/);  
####   
####       at answer (wordy.js:16:11)  
####       at wordy.spec.js:71:24  
####       at Object.toThrow (wordy.spec.js:71:72)  
####       at Object.toThrow (wordy.spec.js:71:72)  
####   
####   ● Wordy › reject problem missing an operand  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Syntax error"  
####     Received message: "Invalid syntax"  
####   
####           28 |  
####           29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####         > 30 |     throw new Error('Invalid syntax');  
####              |           ^  
####           31 |   }  
####           32 |  
####           33 |   let result = Number(tokens[0]);  
####   
####       at answer (wordy.js:30:11)  
####       at wordy.spec.js:77:24  
####       at Object.toThrow (wordy.spec.js:77:45)  
####       at Object.toThrow (wordy.spec.js:77:45)  
####   
####   ● Wordy › reject problem with no operands or operators  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Syntax error"  
####     Received message: "Invalid question"  
####   
####           14 |   const match = question.match(/^What is (.+)\?$/);  
####           15 |   if (!match) {  
####         > 16 |     throw new Error('Invalid question');  
####              |           ^  
####           17 |   }  
####           18 |  
####           19 |   const tokens = match[1].trim().split(/\s+/);  
####   
####       at answer (wordy.js:16:11)  
####       at wordy.spec.js:81:24  
####       at Object.toThrow (wordy.spec.js:81:38)  
####       at Object.toThrow (wordy.spec.js:81:38)  
####   
####   ● Wordy › reject two operations in a row  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Syntax error"  
####     Received message: "Invalid syntax"  
####   
####           28 |  
####           29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####         > 30 |     throw new Error('Invalid syntax');  
####              |           ^  
####           31 |   }  
####           32 |  
####           33 |   let result = Number(tokens[0]);  
####   
####       at answer (wordy.js:30:11)  
####       at wordy.spec.js:85:24  
####       at Object.toThrow (wordy.spec.js:85:52)  
####       at Object.toThrow (wordy.spec.js:85:52)  
####   
####   ● Wordy › reject two numbers in a row  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Syntax error"  
####     Received message: "Invalid syntax"  
####   
####           28 |  
####           29 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####         > 30 |     throw new Error('Invalid syntax');  
####              |           ^  
####           31 |   }  
####           32 |  
####           33 |   let result = Number(tokens[0]);  
####   
####       at answer (wordy.js:30:11)  
####       at wordy.spec.js:91:24  
####       at Object.toThrow (wordy.spec.js:91:49)  
####       at Object.toThrow (wordy.spec.js:91:49)  
####   
####   ● Wordy › reject postfix notation  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Syntax error"  
####     Received message: "Unsupported operation"  
####   
####           41 |  
####           42 |     if (!OPERATIONS[op]) {  
####         > 43 |       throw new Error('Unsupported operation');  
####              |             ^  
####           44 |     }  
####           45 |  
####           46 |     if (Number.isNaN(operand)) {  
####   
####       at answer (wordy.js:43:13)  
####       at wordy.spec.js:97:24  
####       at Object.toThrow (wordy.spec.js:97:47)  
####       at Object.toThrow (wordy.spec.js:97:47)  
####   
####   ● Wordy › reject prefix notation  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Syntax error"  
####     Received message: "Invalid number"  
####   
####           33 |   let result = Number(tokens[0]);  
####           34 |   if (Number.isNaN(result)) {  
####         > 35 |     throw new Error('Invalid number');  
####              |           ^  
####           36 |   }  
####           37 |  
####           38 |   for (let i = 1; i < tokens.length; i += 2) {  
####   
####       at answer (wordy.js:35:11)  
####       at wordy.spec.js:103:24  
####       at Object.toThrow (wordy.spec.js:103:47)  
####       at Object.toThrow (wordy.spec.js:103:47)  
####   
#### Test Suites: 1 failed, 1 total  
#### Tests:       13 failed, 10 passed, 23 total  
#### Snapshots:   0 total  
#### Time:        0.551 s  
#### Ran all test suites matching ./LICENSE|./babel.config.js|./node_modules|./package-lock.json|./package.json|./wordy.js|./wordy.spec.js.  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in wordy.js to resolve the errors.  

Looking at the test failures, I can identify these issues:

1. **"multiplied by"** — the word "by" is an extra token, breaking the odd-length check
2. **"divided by"** — same issue
3. **Error messages** — tests expect `"Syntax error"` and `"Unknown operation"`, not `"Invalid syntax"` / `"Unsupported operation"` / `"Invalid question"`
4. **Validation order** — unknown operations must be detected before syntax checks (e.g. `"What is 52 cubed?"` should throw `"Unknown operation"`, not `"Syntax error"`)

The fix: strip the trailing `"by"` after `multiplied`/`divided`, then validate tokens in the correct order (number → operation → syntax).

wordy.js
```
const OPERATIONS = {
  plus: (a, b) => a + b,
  minus: (a, b) => a - b,
  multiplied: (a, b) => a * b,
  divided: (a, b) => a / b,
};

export const answer = (question) => {
  const match = question.match(/^What is (.+)\?$/);
  if (!match) {
    throw new Error('Unknown operation');
  }

  let tokens = match[1].trim().split(/\s+/);

  // Remove "by" after "multiplied" or "divided"
  tokens = tokens.filter(
    (token, index) =>
      !(
        token === 'by' &&
        index > 0 &&
        (tokens[index - 1] === 'multiplied' || tokens[index - 1] === 'divided')
      )
  );

  // Single number
  if (tokens.length === 1) {
    const num = Number(tokens[0]);
    if (Number.isNaN(num)) {
      throw new Error('Unknown operation');
    }
    return num;
  }

  // First token must be a number
  const first = Number(tokens[0]);
  if (Number.isNaN(first)) {
    throw new Error('Syntax error');
  }

  // Validate operations and operands
  let result = first;
  for (let i = 1; i < tokens.length; i += 2) {
    if (i + 1 >= tokens.length) {
      throw new Error('Syntax error');
    }

    const op = tokens[i];
    if (!OPERATIONS[op]) {
      throw new Error('Unknown operation');
    }

    const operand = Number(tokens[i + 1]);
    if (Number.isNaN(operand)) {
      throw new Error('Syntax error');
    }

    result = OPERATIONS[op](result, operand);
  }

  // Odd number of tokens means two numbers in a row
  if (tokens.length % 2 === 0) {
    throw new Error('Syntax error');
  }

  return result;
};
```

> Tokens: 4.5k sent, 656 received.  
> Applied edit to wordy.js  
```

> test
> jest ./*

FAIL ./wordy.spec.js
  Wordy
    ✓ just a number (3 ms)
    ✓ addition (1 ms)
    ✓ more addition (1 ms)
    ✓ addition with negative numbers
    ✓ large addition (1 ms)
    ✓ subtraction (1 ms)
    ✓ multiplication
    ✓ division
    ✓ multiple additions (1 ms)
    ✓ addition and subtraction (1 ms)
    ✓ multiple subtraction (1 ms)
    ✓ subtraction then addition
    ✓ multiple multiplication (1 ms)
    ✓ addition and multiplication
    ✓ multiple division
    ✕ unknown operation (13 ms)
    ✓ Non math question (1 ms)
    ✓ reject problem missing an operand (1 ms)
    ✕ reject problem with no operands or operators (1 ms)
    ✓ reject two operations in a row
    ✓ reject two numbers in a row (1 ms)
    ✕ reject postfix notation (2 ms)
    ✓ reject prefix notation (1 ms)

  ● Wordy › unknown operation

    expect(received).toThrow(expected)

    Expected message: "Unknown operation"
    Received message: "Syntax error"

          43 |   for (let i = 1; i < tokens.length; i += 2) {
          44 |     if (i + 1 >= tokens.length) {
        > 45 |       throw new Error('Syntax error');
             |             ^
          46 |     }
          47 |
          48 |     const op = tokens[i];

      at answer (wordy.js:45:13)
      at wordy.spec.js:65:24
      at Object.toThrow (wordy.spec.js:65:47)
      at Object.toThrow (wordy.spec.js:65:47)

  ● Wordy › reject problem with no operands or operators

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Unknown operation"

           9 |   const match = question.match(/^What is (.+)\?$/);
          10 |   if (!match) {
        > 11 |     throw new Error('Unknown operation');
             |           ^
          12 |   }
          13 |
          14 |   let tokens = match[1].trim().split(/\s+/);

      at answer (wordy.js:11:11)
      at wordy.spec.js:81:24
      at Object.toThrow (wordy.spec.js:81:38)
      at Object.toThrow (wordy.spec.js:81:38)

  ● Wordy › reject postfix notation

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Unknown operation"

          48 |     const op = tokens[i];
          49 |     if (!OPERATIONS[op]) {
        > 50 |       throw new Error('Unknown operation');
             |             ^
          51 |     }
          52 |
          53 |     const operand = Number(tokens[i + 1]);

      at answer (wordy.js:50:13)
      at wordy.spec.js:97:24
      at Object.toThrow (wordy.spec.js:97:47)
      at Object.toThrow (wordy.spec.js:97:47)

Test Suites: 1 failed, 1 total
Tests:       3 failed, 20 passed, 23 total
Snapshots:   0 total
Time:        0.514 s, estimated 1 s
Ran all test suites matching ./LICENSE|./babel.config.js|./node_modules|./package-lock.json|./package.json|./wordy.js|./wordy.spec.js.

```