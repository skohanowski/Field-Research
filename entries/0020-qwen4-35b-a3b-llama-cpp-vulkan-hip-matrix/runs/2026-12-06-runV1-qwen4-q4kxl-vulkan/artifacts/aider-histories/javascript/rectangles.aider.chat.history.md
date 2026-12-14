
# aider chat started at 2026-12-06 22:11:53

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-vulkan with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added rectangles.js to the chat.  

#### # Instructions  
####   
#### Count the rectangles in an ASCII diagram like the one below.  
####   
#### ```text  
####    +--+  
####   ++  |  
#### +-++--+  
#### |  |  |  
#### +--+--+  
#### ```  
####   
#### The above diagram contains these 6 rectangles:  
####   
#### ```text  
####   
####   
#### +-----+  
#### |     |  
#### +-----+  
#### ```  
####   
#### ```text  
####    +--+  
####    |  |  
####    |  |  
####    |  |  
####    +--+  
#### ```  
####   
#### ```text  
####    +--+  
####    |  |  
####    +--+  
####   
####   
#### ```  
####   
#### ```text  
####   
####   
####    +--+  
####    |  |  
####    +--+  
#### ```  
####   
#### ```text  
####   
####   
#### +--+  
#### |  |  
#### +--+  
#### ```  
####   
#### ```text  
####   
####   ++  
####   ++  
####   
####   
#### ```  
####   
#### You may assume that the input is always a proper rectangle (i.e. the length of every line equals the length of the first line).  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: rectangles.js  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

## Explanation

The task is to count all axis-aligned rectangles in an ASCII diagram. A rectangle is formed when four `+` corners exist at the intersections, and the edges between them are properly drawn with `-` (horizontal) and `|` (vertical) characters.

**Algorithm:**
1. Parse the grid into rows.
2. Collect all `+` positions as candidate corners.
3. For each pair of corners that could form the top-left/top-right of a rectangle, check if a matching bottom pair exists.
4. Validate that all four edges (top, bottom, left, right) are fully drawn between the corners.

rectangles.js
```
//
// This is only a SKELETON file for the 'Rectangles' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export function count(input) {
  const lines = input.split('\n');
  const rows = lines.map(line => line.split(''));

  // Collect all '+' positions
  const corners = [];
  for (let r = 0; r < rows.length; r++) {
    for (let c = 0; c < rows[r].length; c++) {
      if (rows[r][c] === '+') {
        corners.push([r, c]);
      }
    }
  }

  // Build a set for quick lookup
  const cornerSet = new Set(corners.map(([r, c]) => `${r},${c}`));

  // Check if a horizontal segment from (r, c1) to (r, c2) is fully drawn
  function hasHorizontalEdge(r, c1, c2) {
    const start = Math.min(c1, c2);
    const end = Math.max(c1, c2);
    for (let c = start; c <= end; c++) {
      if (c === start || c === end) {
        if (rows[r][c] !== '+') return false;
      } else {
        if (rows[r][c] !== '-') return false;
      }
    }
    return true;
  }

  // Check if a vertical segment from (r1, c) to (r2, c) is fully drawn
  function hasVerticalEdge(r1, c, r2) {
    const start = Math.min(r1, r2);
    const end = Math.max(r1, r2);
    for (let r = start; r <= end; r++) {
      if (r === start || r === end) {
        if (rows[r][c] !== '+') return false;
      } else {
        if (rows[r][c] !== '|') return false;
      }
    }
    return true;
  }

  let rectCount = 0;

  // For each pair of corners that could be top-left and top-right
  for (let i = 0; i < corners.length; i++) {
    for (let j = i + 1; j < corners.length; j++) {
      const [r1, c1] = corners[i];
      const [r2, c2] = corners[j];

      // Must be on the same row (top edge)
      if (r1 !== r2) continue;
      if (c1 >= c2) continue;

      // Check top edge
      if (!hasHorizontalEdge(r1, c1, c2)) continue;

      // Look for bottom corners at (r3, c1) and (r3, c2) where r3 > r1
      for (let r3 = r1 + 1; r3 < rows.length; r3++) {
        if (!cornerSet.has(`${r3},${c1}`)) continue;
        if (!cornerSet.has(`${r3},${c2}`)) continue;

        // Check all four edges
        if (
          hasHorizontalEdge(r3, c1, c2) &&
          hasVerticalEdge(r1, c1, r3) &&
          hasVerticalEdge(r1, c2, r3)
        ) {
          rectCount++;
        }
      }
    }
  }

  return rectCount;
}
```

> Tokens: 1.0k sent, 936 received.  
> Applied edit to rectangles.js  
```

> test
> jest ./*

FAIL ./rectangles.spec.js
  Rectangles
    ✕ no rows (2 ms)
    ✕ no columns (1 ms)
    ✕ no rectangles (1 ms)
    ✕ one rectangle (1 ms)
    ✕ two rectangles without shared parts (1 ms)
    ✕ five rectangles with shared parts
    ✕ rectangle of height 1 is counted
    ✕ rectangle of width 1 is counted
    ✕ 1x1 square is counted
    ✕ only complete rectangles are counted
    ✕ rectangles can be of different sizes
    ✕ corner is required for a rectangle to be complete
    ✕ large input with many rectangles (1 ms)
    ✕ rectangles must have four sides (1 ms)

  ● Rectangles › no rows

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:6:25)

  ● Rectangles › no columns

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:13:25)

  ● Rectangles › no rectangles

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:20:25)

  ● Rectangles › one rectangle

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:27:25)

  ● Rectangles › two rectangles without shared parts

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:34:25)

  ● Rectangles › five rectangles with shared parts

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:41:25)

  ● Rectangles › rectangle of height 1 is counted

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:48:25)

  ● Rectangles › rectangle of width 1 is counted

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:55:25)

  ● Rectangles › 1x1 square is counted

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:62:25)

  ● Rectangles › only complete rectangles are counted

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:69:25)

  ● Rectangles › rectangles can be of different sizes

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:76:25)

  ● Rectangles › corner is required for a rectangle to be complete

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:89:25)

  ● Rectangles › large input with many rectangles

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:102:25)

  ● Rectangles › rectangles must have four sides

    TypeError: input.split is not a function

       5 |
       6 | export function count(input) {
    >  7 |   const lines = input.split('\n');
         |                       ^
       8 |   const rows = lines.map(line => line.split(''));
       9 |
      10 |   // Collect all '+' positions

      at split (rectangles.js:7:23)
      at Object.<anonymous> (rectangles.spec.js:118:25)

Test Suites: 1 failed, 1 total
Tests:       14 failed, 14 total
Snapshots:   0 total
Time:        0.555 s
Ran all test suites matching ./LICENSE|./babel.config.js|./node_modules|./package-lock.json|./package.json|./rectangles.js|./rectangles.spec.js.

```
####   
#### > test  
#### > jest ./*  
####   
#### FAIL ./rectangles.spec.js  
####   Rectangles  
####     ✕ no rows (2 ms)  
####     ✕ no columns (1 ms)  
####     ✕ no rectangles (1 ms)  
####     ✕ one rectangle (1 ms)  
####     ✕ two rectangles without shared parts (1 ms)  
####     ✕ five rectangles with shared parts  
####     ✕ rectangle of height 1 is counted  
####     ✕ rectangle of width 1 is counted  
####     ✕ 1x1 square is counted  
####     ✕ only complete rectangles are counted  
####     ✕ rectangles can be of different sizes  
####     ✕ corner is required for a rectangle to be complete  
####     ✕ large input with many rectangles (1 ms)  
####     ✕ rectangles must have four sides (1 ms)  
####   
####   ● Rectangles › no rows  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:6:25)  
####   
####   ● Rectangles › no columns  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:13:25)  
####   
####   ● Rectangles › no rectangles  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:20:25)  
####   
####   ● Rectangles › one rectangle  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:27:25)  
####   
####   ● Rectangles › two rectangles without shared parts  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:34:25)  
####   
####   ● Rectangles › five rectangles with shared parts  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:41:25)  
####   
####   ● Rectangles › rectangle of height 1 is counted  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:48:25)  
####   
####   ● Rectangles › rectangle of width 1 is counted  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:55:25)  
####   
####   ● Rectangles › 1x1 square is counted  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:62:25)  
####   
####   ● Rectangles › only complete rectangles are counted  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:69:25)  
####   
####   ● Rectangles › rectangles can be of different sizes  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:76:25)  
####   
####   ● Rectangles › corner is required for a rectangle to be complete  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:89:25)  
####   
####   ● Rectangles › large input with many rectangles  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:102:25)  
####   
####   ● Rectangles › rectangles must have four sides  
####   
####     TypeError: input.split is not a function  
####   
####        5 |  
####        6 | export function count(input) {  
####     >  7 |   const lines = input.split('\n');  
####          |                       ^  
####        8 |   const rows = lines.map(line => line.split(''));  
####        9 |  
####       10 |   // Collect all '+' positions  
####   
####       at split (rectangles.js:7:23)  
####       at Object.<anonymous> (rectangles.spec.js:118:25)  
####   
#### Test Suites: 1 failed, 1 total  
#### Tests:       14 failed, 14 total  
#### Snapshots:   0 total  
#### Time:        0.555 s  
#### Ran all test suites matching ./LICENSE|./babel.config.js|./node_modules|./package-lock.json|./package.json|./rectangles.js|./rectangles.spec.js.  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in rectangles.js to resolve the errors.  

The tests pass an **array of strings** (one per row) rather than a single newline-joined string, which is why `input.split` fails. I'll normalize the input so both forms work, and also handle empty input safely.

rectangles.js
```
//
// This is only a SKELETON file for the 'Rectangles' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export function count(input) {
  // Accept either an array of lines or a single (newline separated) string
  let lines;
  if (Array.isArray(input)) {
    lines = input.map(line => String(line).split(''));
  } else if (typeof input === 'string') {
    lines = input.split('\n').map(line => line.split(''));
  } else {
    lines = [];
  }

  // Drop trailing empty lines so they don't affect the result
  while (lines.length > 0 && lines[lines.length - 1].length === 0) {
    lines.pop();
  }

  if (lines.length === 0) {
    return 0;
  }

  const width = Math.max(...lines.map(line => line.length));
  // Pad rows so every line has the same length
  const rows = lines.map(line => {
    const padded = line.slice();
    while (padded.length < width) {
      padded.push(' ');
    }
    return padded;
  });

  // Collect all '+' positions
  const corners = [];
  for (let r = 0; r < rows.length; r++) {
    for (let c = 0; c < rows[r].length; c++) {
      if (rows[r][c] === '+') {
        corners.push([r, c]);
      }
    }
  }

  // Build a set for quick lookup
  const cornerSet = new Set(corners.map(([r, c]) => `${r},${c}`));

  // Check if a horizontal segment from (r, c1) to (r, c2) is fully drawn
  function hasHorizontalEdge(r, c1, c2) {
    const start = Math.min(c1, c2);
    const end = Math.max(c1, c2);
    for (let c = start; c <= end; c++) {
      if (c === start || c === end) {
        if (rows[r][c] !== '+') return false;
      } else {
        if (rows[r][c] !== '-') return false;
      }
    }
    return true;
  }

  // Check if a vertical segment from (r1, c) to (r2, c) is fully drawn
  function hasVerticalEdge(r1, c, r2) {
    const start = Math.min(r1, r2);
    const end = Math.max(r1, r2);
    for (let r = start; r <= end; r++) {
      if (r === start || r === end) {
        if (rows[r][c] !== '+') return false;
      } else {
        if (rows[r][c] !== '|') return false;
      }
    }
    return true;
  }

  let rectCount = 0;

  // For each pair of corners that could be top-left and top-right
  for (let i = 0; i < corners.length; i++) {
    for (let j = i + 1; j < corners.length; j++) {
      const [r1, c1] = corners[i];
      const [r2, c2] = corners[j];

      // Must be on the same row (top edge)
      if (r1 !== r2) continue;
      if (c1 >= c2) continue;

      // Check top edge
      if (!hasHorizontalEdge(r1, c1, c2)) continue;

      // Look for bottom corners at (r3, c1) and (r3, c2) where r3 > r1
      for (let r3 = r1 + 1; r3 < rows.length; r3++) {
        if (!cornerSet.has(`${r3},${c1}`)) continue;
        if (!cornerSet.has(`${r3},${c2}`)) continue;

        // Check all four edges
        if (
          hasHorizontalEdge(r3, c1, c2) &&
          hasVerticalEdge(r1, c1, r3) &&
          hasVerticalEdge(r1, c2, r3)
        ) {
          rectCount++;
        }
      }
    }
  }

  return rectCount;
}
```

> Tokens: 4.8k sent, 1.1k received.  
> Applied edit to rectangles.js  
```

> test
> jest ./*

FAIL ./rectangles.spec.js
  Rectangles
    ✓ no rows (2 ms)
    ✓ no columns (1 ms)
    ✓ no rectangles (1 ms)
    ✓ one rectangle
    ✓ two rectangles without shared parts
    ✕ five rectangles with shared parts (2 ms)
    ✓ rectangle of height 1 is counted (1 ms)
    ✓ rectangle of width 1 is counted
    ✓ 1x1 square is counted
    ✓ only complete rectangles are counted (1 ms)
    ✕ rectangles can be of different sizes (1 ms)
    ✕ corner is required for a rectangle to be complete
    ✕ large input with many rectangles (1 ms)
    ✓ rectangles must have four sides

  ● Rectangles › five rectangles with shared parts

    expect(received).toEqual(expected) // deep equality

    Expected: 5
    Received: 3

      41 |     const actual = count(['  +-+', '  | |', '+-+-+', '| | |', '+-+-+']);
      42 |
    > 43 |     expect(actual).toEqual(expected);
         |                    ^
      44 |   });
      45 |
      46 |   test('rectangle of height 1 is counted', () => {

      at Object.toEqual (rectangles.spec.js:43:20)

  ● Rectangles › rectangles can be of different sizes

    expect(received).toEqual(expected) // deep equality

    Expected: 3
    Received: 1

      82 |     ]);
      83 |
    > 84 |     expect(actual).toEqual(expected);
         |                    ^
      85 |   });
      86 |
      87 |   test('corner is required for a rectangle to be complete', () => {

      at Object.toEqual (rectangles.spec.js:84:20)

  ● Rectangles › corner is required for a rectangle to be complete

    expect(received).toEqual(expected) // deep equality

    Expected: 2
    Received: 1

       95 |     ]);
       96 |
    >  97 |     expect(actual).toEqual(expected);
          |                    ^
       98 |   });
       99 |
      100 |   test('large input with many rectangles', () => {

      at Object.toEqual (rectangles.spec.js:97:20)

  ● Rectangles › large input with many rectangles

    expect(received).toEqual(expected) // deep equality

    Expected: 60
    Received: 10

      111 |     ]);
      112 |
    > 113 |     expect(actual).toEqual(expected);
          |                    ^
      114 |   });
      115 |
      116 |   test('rectangles must have four sides', () => {

      at Object.toEqual (rectangles.spec.js:113:20)

Test Suites: 1 failed, 1 total
Tests:       4 failed, 10 passed, 14 total
Snapshots:   0 total
Time:        0.534 s, estimated 1 s
Ran all test suites matching ./LICENSE|./babel.config.js|./node_modules|./package-lock.json|./package.json|./rectangles.js|./rectangles.spec.js.

```