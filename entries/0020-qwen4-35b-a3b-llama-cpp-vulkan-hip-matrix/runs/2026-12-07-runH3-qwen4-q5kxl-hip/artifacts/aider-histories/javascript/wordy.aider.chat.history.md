
# aider chat started at 2026-12-07 05:12:01

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-hip with whole edit format  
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
// Solution for the 'Wordy' exercise.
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

  const expression = match[1].trim();

  // Handle a bare number (Iteration 0)
  if (/^-?\d+$/.test(expression)) {
    return parseInt(expression, 10);
  }

  const tokens = expression.split(/\s+/);

  if (tokens.length < 3 || tokens.length % 2 === 0) {
    throw new Error('Invalid syntax');
  }

  let result = parseInt(tokens[0], 10);
  if (isNaN(result)) {
    throw new Error('Invalid syntax');
  }

  for (let i = 1; i < tokens.length; i += 2) {
    const op = tokens[i];
    const operand = parseInt(tokens[i + 1], 10);

    if (!OPERATIONS[op] || isNaN(operand)) {
      throw new Error('Invalid operation or syntax');
    }

    result = OPERATIONS[op](result, operand);
  }

  return result;
};
```

> Tokens: 1.1k sent, 352 received.  
> Applied edit to wordy.js  
```

> test
> jest ./*

FAIL ./wordy.spec.js
  Wordy
    ✓ just a number (3 ms)
    ✓ addition
    ✓ more addition (1 ms)
    ✓ addition with negative numbers (1 ms)
    ✓ large addition
    ✓ subtraction (1 ms)
    ✕ multiplication (1 ms)
    ✕ division
    ✓ multiple additions
    ✓ addition and subtraction (1 ms)
    ✓ multiple subtraction (1 ms)
    ✓ subtraction then addition (1 ms)
    ✕ multiple multiplication
    ✕ addition and multiplication
    ✕ multiple division (1 ms)
    ✕ unknown operation (12 ms)
    ✕ Non math question (2 ms)
    ✕ reject problem missing an operand (1 ms)
    ✕ reject problem with no operands or operators (2 ms)
    ✕ reject two operations in a row (1 ms)
    ✕ reject two numbers in a row (1 ms)
    ✕ reject postfix notation (1 ms)
    ✕ reject prefix notation (1 ms)

  ● Wordy › multiplication

    Invalid syntax

      26 |
      27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
    > 28 |     throw new Error('Invalid syntax');
         |           ^
      29 |   }
      30 |
      31 |   let result = parseInt(tokens[0], 10);

      at answer (wordy.js:28:11)
      at Object.<anonymous> (wordy.spec.js:29:18)

  ● Wordy › division

    Invalid syntax

      26 |
      27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
    > 28 |     throw new Error('Invalid syntax');
         |           ^
      29 |   }
      30 |
      31 |   let result = parseInt(tokens[0], 10);

      at answer (wordy.js:28:11)
      at Object.<anonymous> (wordy.spec.js:33:18)

  ● Wordy › multiple multiplication

    Invalid operation or syntax

      39 |
      40 |     if (!OPERATIONS[op] || isNaN(operand)) {
    > 41 |       throw new Error('Invalid operation or syntax');
         |             ^
      42 |     }
      43 |
      44 |     result = OPERATIONS[op](result, operand);

      at answer (wordy.js:41:13)
      at Object.<anonymous> (wordy.spec.js:53:18)

  ● Wordy › addition and multiplication

    Invalid syntax

      26 |
      27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
    > 28 |     throw new Error('Invalid syntax');
         |           ^
      29 |   }
      30 |
      31 |   let result = parseInt(tokens[0], 10);

      at answer (wordy.js:28:11)
      at Object.<anonymous> (wordy.spec.js:57:18)

  ● Wordy › multiple division

    Invalid operation or syntax

      39 |
      40 |     if (!OPERATIONS[op] || isNaN(operand)) {
    > 41 |       throw new Error('Invalid operation or syntax');
         |             ^
      42 |     }
      43 |
      44 |     result = OPERATIONS[op](result, operand);

      at answer (wordy.js:41:13)
      at Object.<anonymous> (wordy.spec.js:61:18)

  ● Wordy › unknown operation

    expect(received).toThrow(expected)

    Expected message: "Unknown operation"
    Received message: "Invalid syntax"

          26 |
          27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
        > 28 |     throw new Error('Invalid syntax');
             |           ^
          29 |   }
          30 |
          31 |   let result = parseInt(tokens[0], 10);

      at answer (wordy.js:28:11)
      at wordy.spec.js:65:24
      at Object.toThrow (wordy.spec.js:65:47)
      at Object.toThrow (wordy.spec.js:65:47)

  ● Wordy › Non math question

    expect(received).toThrow(expected)

    Expected message: "Unknown operation"
    Received message: "Invalid question"

          13 |   const match = question.match(/^What is (.+)\?$/);
          14 |   if (!match) {
        > 15 |     throw new Error('Invalid question');
             |           ^
          16 |   }
          17 |
          18 |   const expression = match[1].trim();

      at answer (wordy.js:15:11)
      at wordy.spec.js:71:24
      at Object.toThrow (wordy.spec.js:71:72)
      at Object.toThrow (wordy.spec.js:71:72)

  ● Wordy › reject problem missing an operand

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid syntax"

          26 |
          27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
        > 28 |     throw new Error('Invalid syntax');
             |           ^
          29 |   }
          30 |
          31 |   let result = parseInt(tokens[0], 10);

      at answer (wordy.js:28:11)
      at wordy.spec.js:77:24
      at Object.toThrow (wordy.spec.js:77:45)
      at Object.toThrow (wordy.spec.js:77:45)

  ● Wordy › reject problem with no operands or operators

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid question"

          13 |   const match = question.match(/^What is (.+)\?$/);
          14 |   if (!match) {
        > 15 |     throw new Error('Invalid question');
             |           ^
          16 |   }
          17 |
          18 |   const expression = match[1].trim();

      at answer (wordy.js:15:11)
      at wordy.spec.js:81:24
      at Object.toThrow (wordy.spec.js:81:38)
      at Object.toThrow (wordy.spec.js:81:38)

  ● Wordy › reject two operations in a row

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid syntax"

          26 |
          27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
        > 28 |     throw new Error('Invalid syntax');
             |           ^
          29 |   }
          30 |
          31 |   let result = parseInt(tokens[0], 10);

      at answer (wordy.js:28:11)
      at wordy.spec.js:85:24
      at Object.toThrow (wordy.spec.js:85:52)
      at Object.toThrow (wordy.spec.js:85:52)

  ● Wordy › reject two numbers in a row

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid syntax"

          26 |
          27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
        > 28 |     throw new Error('Invalid syntax');
             |           ^
          29 |   }
          30 |
          31 |   let result = parseInt(tokens[0], 10);

      at answer (wordy.js:28:11)
      at wordy.spec.js:91:24
      at Object.toThrow (wordy.spec.js:91:49)
      at Object.toThrow (wordy.spec.js:91:49)

  ● Wordy › reject postfix notation

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid operation or syntax"

          39 |
          40 |     if (!OPERATIONS[op] || isNaN(operand)) {
        > 41 |       throw new Error('Invalid operation or syntax');
             |             ^
          42 |     }
          43 |
          44 |     result = OPERATIONS[op](result, operand);

      at answer (wordy.js:41:13)
      at wordy.spec.js:97:24
      at Object.toThrow (wordy.spec.js:97:47)
      at Object.toThrow (wordy.spec.js:97:47)

  ● Wordy › reject prefix notation

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Invalid syntax"

          31 |   let result = parseInt(tokens[0], 10);
          32 |   if (isNaN(result)) {
        > 33 |     throw new Error('Invalid syntax');
             |           ^
          34 |   }
          35 |
          36 |   for (let i = 1; i < tokens.length; i += 2) {

      at answer (wordy.js:33:11)
      at wordy.spec.js:103:24
      at Object.toThrow (wordy.spec.js:103:47)
      at Object.toThrow (wordy.spec.js:103:47)

Test Suites: 1 failed, 1 total
Tests:       13 failed, 10 passed, 23 total
Snapshots:   0 total
Time:        0.563 s
Ran all test suites matching ./LICENSE|./babel.config.js|./node_modules|./package-lock.json|./package.json|./wordy.js|./wordy.spec.js.

```
####   
#### > test  
#### > jest ./*  
####   
#### FAIL ./wordy.spec.js  
####   Wordy  
####     ✓ just a number (3 ms)  
####     ✓ addition  
####     ✓ more addition (1 ms)  
####     ✓ addition with negative numbers (1 ms)  
####     ✓ large addition  
####     ✓ subtraction (1 ms)  
####     ✕ multiplication (1 ms)  
####     ✕ division  
####     ✓ multiple additions  
####     ✓ addition and subtraction (1 ms)  
####     ✓ multiple subtraction (1 ms)  
####     ✓ subtraction then addition (1 ms)  
####     ✕ multiple multiplication  
####     ✕ addition and multiplication  
####     ✕ multiple division (1 ms)  
####     ✕ unknown operation (12 ms)  
####     ✕ Non math question (2 ms)  
####     ✕ reject problem missing an operand (1 ms)  
####     ✕ reject problem with no operands or operators (2 ms)  
####     ✕ reject two operations in a row (1 ms)  
####     ✕ reject two numbers in a row (1 ms)  
####     ✕ reject postfix notation (1 ms)  
####     ✕ reject prefix notation (1 ms)  
####   
####   ● Wordy › multiplication  
####   
####     Invalid syntax  
####   
####       26 |  
####       27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####     > 28 |     throw new Error('Invalid syntax');  
####          |           ^  
####       29 |   }  
####       30 |  
####       31 |   let result = parseInt(tokens[0], 10);  
####   
####       at answer (wordy.js:28:11)  
####       at Object.<anonymous> (wordy.spec.js:29:18)  
####   
####   ● Wordy › division  
####   
####     Invalid syntax  
####   
####       26 |  
####       27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####     > 28 |     throw new Error('Invalid syntax');  
####          |           ^  
####       29 |   }  
####       30 |  
####       31 |   let result = parseInt(tokens[0], 10);  
####   
####       at answer (wordy.js:28:11)  
####       at Object.<anonymous> (wordy.spec.js:33:18)  
####   
####   ● Wordy › multiple multiplication  
####   
####     Invalid operation or syntax  
####   
####       39 |  
####       40 |     if (!OPERATIONS[op] || isNaN(operand)) {  
####     > 41 |       throw new Error('Invalid operation or syntax');  
####          |             ^  
####       42 |     }  
####       43 |  
####       44 |     result = OPERATIONS[op](result, operand);  
####   
####       at answer (wordy.js:41:13)  
####       at Object.<anonymous> (wordy.spec.js:53:18)  
####   
####   ● Wordy › addition and multiplication  
####   
####     Invalid syntax  
####   
####       26 |  
####       27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####     > 28 |     throw new Error('Invalid syntax');  
####          |           ^  
####       29 |   }  
####       30 |  
####       31 |   let result = parseInt(tokens[0], 10);  
####   
####       at answer (wordy.js:28:11)  
####       at Object.<anonymous> (wordy.spec.js:57:18)  
####   
####   ● Wordy › multiple division  
####   
####     Invalid operation or syntax  
####   
####       39 |  
####       40 |     if (!OPERATIONS[op] || isNaN(operand)) {  
####     > 41 |       throw new Error('Invalid operation or syntax');  
####          |             ^  
####       42 |     }  
####       43 |  
####       44 |     result = OPERATIONS[op](result, operand);  
####   
####       at answer (wordy.js:41:13)  
####       at Object.<anonymous> (wordy.spec.js:61:18)  
####   
####   ● Wordy › unknown operation  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Unknown operation"  
####     Received message: "Invalid syntax"  
####   
####           26 |  
####           27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####         > 28 |     throw new Error('Invalid syntax');  
####              |           ^  
####           29 |   }  
####           30 |  
####           31 |   let result = parseInt(tokens[0], 10);  
####   
####       at answer (wordy.js:28:11)  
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
####           13 |   const match = question.match(/^What is (.+)\?$/);  
####           14 |   if (!match) {  
####         > 15 |     throw new Error('Invalid question');  
####              |           ^  
####           16 |   }  
####           17 |  
####           18 |   const expression = match[1].trim();  
####   
####       at answer (wordy.js:15:11)  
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
####           26 |  
####           27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####         > 28 |     throw new Error('Invalid syntax');  
####              |           ^  
####           29 |   }  
####           30 |  
####           31 |   let result = parseInt(tokens[0], 10);  
####   
####       at answer (wordy.js:28:11)  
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
####           13 |   const match = question.match(/^What is (.+)\?$/);  
####           14 |   if (!match) {  
####         > 15 |     throw new Error('Invalid question');  
####              |           ^  
####           16 |   }  
####           17 |  
####           18 |   const expression = match[1].trim();  
####   
####       at answer (wordy.js:15:11)  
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
####           26 |  
####           27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####         > 28 |     throw new Error('Invalid syntax');  
####              |           ^  
####           29 |   }  
####           30 |  
####           31 |   let result = parseInt(tokens[0], 10);  
####   
####       at answer (wordy.js:28:11)  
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
####           26 |  
####           27 |   if (tokens.length < 3 || tokens.length % 2 === 0) {  
####         > 28 |     throw new Error('Invalid syntax');  
####              |           ^  
####           29 |   }  
####           30 |  
####           31 |   let result = parseInt(tokens[0], 10);  
####   
####       at answer (wordy.js:28:11)  
####       at wordy.spec.js:91:24  
####       at Object.toThrow (wordy.spec.js:91:49)  
####       at Object.toThrow (wordy.spec.js:91:49)  
####   
####   ● Wordy › reject postfix notation  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Syntax error"  
####     Received message: "Invalid operation or syntax"  
####   
####           39 |  
####           40 |     if (!OPERATIONS[op] || isNaN(operand)) {  
####         > 41 |       throw new Error('Invalid operation or syntax');  
####              |             ^  
####           42 |     }  
####           43 |  
####           44 |     result = OPERATIONS[op](result, operand);  
####   
####       at answer (wordy.js:41:13)  
####       at wordy.spec.js:97:24  
####       at Object.toThrow (wordy.spec.js:97:47)  
####       at Object.toThrow (wordy.spec.js:97:47)  
####   
####   ● Wordy › reject prefix notation  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Syntax error"  
####     Received message: "Invalid syntax"  
####   
####           31 |   let result = parseInt(tokens[0], 10);  
####           32 |   if (isNaN(result)) {  
####         > 33 |     throw new Error('Invalid syntax');  
####              |           ^  
####           34 |   }  
####           35 |  
####           36 |   for (let i = 1; i < tokens.length; i += 2) {  
####   
####       at answer (wordy.js:33:11)  
####       at wordy.spec.js:103:24  
####       at Object.toThrow (wordy.spec.js:103:47)  
####       at Object.toThrow (wordy.spec.js:103:47)  
####   
#### Test Suites: 1 failed, 1 total  
#### Tests:       13 failed, 10 passed, 23 total  
#### Snapshots:   0 total  
#### Time:        0.563 s  
#### Ran all test suites matching ./LICENSE|./babel.config.js|./node_modules|./package-lock.json|./package.json|./wordy.js|./wordy.spec.js.  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in wordy.js to resolve the errors.  

Looking at the failures, there are three categories of issues:

1. **Missing operation words** — `"multiplied by"` and `"divided by"` produce 4 tokens instead of 3, so the odd-length check rejects them.
2. **Wrong error messages** — tests expect `"Syntax error"` and `"Unknown operation"`, but the code throws `"Invalid syntax"`, `"Invalid question"`, and `"Invalid operation or syntax"`.
3. **Non-math questions** — the regex rejects them with `"Invalid question"` instead of `"Unknown operation"`.

Here's the fixed file:

wordy.js
```
//
// Solution for the 'Wordy' exercise.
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
    throw new Error('Unknown operation');
  }

  const expression = match[1].trim();

  // Handle a bare number (Iteration 0)
  if (/^-?\d+$/.test(expression)) {
    return parseInt(expression, 10);
  }

  // Tokenize, stripping trailing "by" from "multiplied by" / "divided by"
  const tokens = expression
    .split(/\s+/)
    .filter((t) => t !== 'by');

  if (tokens.length < 3 || tokens.length % 2 === 0) {
    throw new Error('Syntax error');
  }

  let result = parseInt(tokens[0], 10);
  if (isNaN(result)) {
    throw new Error('Syntax error');
  }

  for (let i = 1; i < tokens.length; i += 2) {
    const op = tokens[i];
    const operand = parseInt(tokens[i + 1], 10);

    if (!OPERATIONS[op]) {
      throw new Error('Unknown operation');
    }

    if (isNaN(operand)) {
      throw new Error('Syntax error');
    }

    result = OPERATIONS[op](result, operand);
  }

  return result;
};
```

> Tokens: 4.3k sent, 531 received.  
> Applied edit to wordy.js  
```

> test
> jest ./*

FAIL ./wordy.spec.js
  Wordy
    ✓ just a number (3 ms)
    ✓ addition
    ✓ more addition (1 ms)
    ✓ addition with negative numbers (1 ms)
    ✓ large addition
    ✓ subtraction
    ✓ multiplication (1 ms)
    ✓ division (1 ms)
    ✓ multiple additions (1 ms)
    ✓ addition and subtraction
    ✓ multiple subtraction
    ✓ subtraction then addition
    ✓ multiple multiplication (1 ms)
    ✓ addition and multiplication
    ✓ multiple division (1 ms)
    ✕ unknown operation (13 ms)
    ✓ Non math question
    ✓ reject problem missing an operand (1 ms)
    ✕ reject problem with no operands or operators (2 ms)
    ✓ reject two operations in a row (1 ms)
    ✓ reject two numbers in a row
    ✕ reject postfix notation (2 ms)
    ✓ reject prefix notation (1 ms)

  ● Wordy › unknown operation

    expect(received).toThrow(expected)

    Expected message: "Unknown operation"
    Received message: "Syntax error"

          29 |
          30 |   if (tokens.length < 3 || tokens.length % 2 === 0) {
        > 31 |     throw new Error('Syntax error');
             |           ^
          32 |   }
          33 |
          34 |   let result = parseInt(tokens[0], 10);

      at answer (wordy.js:31:11)
      at wordy.spec.js:65:24
      at Object.toThrow (wordy.spec.js:65:47)
      at Object.toThrow (wordy.spec.js:65:47)

  ● Wordy › reject problem with no operands or operators

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Unknown operation"

          13 |   const match = question.match(/^What is (.+)\?$/);
          14 |   if (!match) {
        > 15 |     throw new Error('Unknown operation');
             |           ^
          16 |   }
          17 |
          18 |   const expression = match[1].trim();

      at answer (wordy.js:15:11)
      at wordy.spec.js:81:24
      at Object.toThrow (wordy.spec.js:81:38)
      at Object.toThrow (wordy.spec.js:81:38)

  ● Wordy › reject postfix notation

    expect(received).toThrow(expected)

    Expected message: "Syntax error"
    Received message: "Unknown operation"

          42 |
          43 |     if (!OPERATIONS[op]) {
        > 44 |       throw new Error('Unknown operation');
             |             ^
          45 |     }
          46 |
          47 |     if (isNaN(operand)) {

      at answer (wordy.js:44:13)
      at wordy.spec.js:97:24
      at Object.toThrow (wordy.spec.js:97:47)
      at Object.toThrow (wordy.spec.js:97:47)

Test Suites: 1 failed, 1 total
Tests:       3 failed, 20 passed, 23 total
Snapshots:   0 total
Time:        0.515 s, estimated 1 s
Ran all test suites matching ./LICENSE|./babel.config.js|./node_modules|./package-lock.json|./package.json|./wordy.js|./wordy.spec.js.

```