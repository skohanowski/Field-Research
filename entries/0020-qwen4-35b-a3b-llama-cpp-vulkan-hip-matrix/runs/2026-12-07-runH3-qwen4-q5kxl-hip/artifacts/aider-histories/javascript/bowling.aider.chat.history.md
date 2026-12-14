
# aider chat started at 2026-12-07 04:39:29

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-hip with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added bowling.js to the chat.  

#### # Instructions  
####   
#### Score a bowling game.  
####   
#### Bowling is a game where players roll a heavy ball to knock down pins arranged in a triangle.  
#### Write code to keep track of the score of a game of bowling.  
####   
#### ## Scoring Bowling  
####   
#### The game consists of 10 frames.  
#### A frame is composed of one or two ball throws with 10 pins standing at frame initialization.  
#### There are three cases for the tabulation of a frame.  
####   
#### - An open frame is where a score of less than 10 is recorded for the frame.  
####   In this case the score for the frame is the number of pins knocked down.  
####   
#### - A spare is where all ten pins are knocked down by the second throw.  
####   The total value of a spare is 10 plus the number of pins knocked down in their next throw.  
####   
#### - A strike is where all ten pins are knocked down by the first throw.  
####   The total value of a strike is 10 plus the number of pins knocked down in the next two throws.  
####   If a strike is immediately followed by a second strike, then the value of the first strike cannot be determined until the ball is thrown one more time.  
####   
#### Here is a three frame example:  
####   
#### |  Frame 1   |  Frame 2   |     Frame 3      |  
#### | :--------: | :--------: | :--------------: |  
#### | X (strike) | 5/ (spare) | 9 0 (open frame) |  
####   
#### Frame 1 is (10 + 5 + 5) = 20  
####   
#### Frame 2 is (5 + 5 + 9) = 19  
####   
#### Frame 3 is (9 + 0) = 9  
####   
#### This means the current running total is 48.  
####   
#### The tenth frame in the game is a special case.  
#### If someone throws a spare or a strike then they get one or two fill balls respectively.  
#### Fill balls exist to calculate the total of the 10th frame.  
#### Scoring a strike or spare on the fill ball does not give the player more fill balls.  
#### The total value of the 10th frame is the total number of pins knocked down.  
####   
#### For a tenth frame of X1/ (strike and a spare), the total value is 20.  
####   
#### For a tenth frame of XXX (three strikes), the total value is 30.  
####   
#### ## Requirements  
####   
#### Write code to keep track of the score of a game of bowling.  
#### It should support two operations:  
####   
#### - `roll(pins : int)` is called each time the player rolls a ball.  
####   The argument is the number of pins knocked down.  
#### - `score() : int` is called only at the very end of the game.  
####   It returns the total score for that game.  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: bowling.js  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

Here's the implementation. I'm tracking rolls in a flat array and scoring with the standard index-walk, which handles strikes, spares, and the tenth-frame fill balls naturally.

bowling.js
```
//
// Solution for the 'Bowling' exercise.
//

export class Bowling {
  #rolls = [];

  roll(pins) {
    if (!Number.isInteger(pins) || pins < 0 || pins > 10) {
      throw new Error('Rolls must be a whole number of pins between 0 and 10');
    }

    const rollNumber = this.#rolls.length;

    // A strike ends the frame, so the next roll starts a fresh frame.
    if (rollNumber > 0 && this.#rolls[rollNumber - 1] === 10) {
      this.#assertFrameNotFull(rollNumber);
    } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {
      throw new Error('A frame cannot knock down more than 10 pins');
    } else {
      this.#assertFrameNotFull(rollNumber);
    }

    this.#rolls.push(pins);
  }

  score() {
    if (this.#rolls.length < 10) {
      throw new Error('Check score of a completed game only');
    }

    let total = 0;
    let rollNumber = 0;

    for (let frame = 0; frame < 10; frame += 1) {
      if (this.#rolls[rollNumber] === 10) {
        // Strike: 10 plus the next two rolls.
        total += 10 + (this.#rolls[rollNumber + 1] ?? 0) + (this.#rolls[rollNumber + 2] ?? 0);
        rollNumber += 1;
      } else {
        const first = this.#rolls[rollNumber] ?? 0;
        const second = this.#rolls[rollNumber + 1] ?? 0;

        if (first + second === 10) {
          // Spare: 10 plus the next roll.
          total += 10 + (this.#rolls[rollNumber + 2] ?? 0);
        } else {
          // Open frame: just the pins knocked down.
          total += first + second;
        }

        rollNumber += 2;
      }
    }

    return total;
  }

  #assertFrameNotFull(rollNumber) {
    const frame = Math.floor(rollNumber / 2);

    if (frame >= 10) {
      throw new Error('The game already has 10 frames');
    }

    // Frames 1-9 take at most two rolls, the tenth takes three.
    const rollsInFrame = rollNumber - frame * 2;
    const maxRolls = frame === 9 ? 3 : 2;

    if (rollsInFrame >= maxRolls) {
      throw new Error('Too many rolls in this frame');
    }
  }
}
```

A few notes on the design:

- Rolls are stored flat rather than grouped into frames. The scoring loop walks the array with a `rollNumber` cursor, which is the usual way to handle the fact that a strike consumes one roll while an open frame consumes two.
- The tenth frame needs no special case in `score()`. Fill balls are simply extra rolls that get added to the frame total, and a strike or spare there is not re-bonused because the loop stops after frame 10.
- `roll()` validates that a frame never exceeds 10 pins and that the game does not go past 10 frames, so bad input fails loudly instead of silently producing a wrong score.
- `score()` throws if fewer than 10 rolls have been made, matching the "called only at the very end" requirement.

I have not run the test suite here, so if your exercise expects specific error messages or prefers silent handling of invalid rolls, let me know and I'll adjust.

> Tokens: 1.4k sent, 918 received.  
> Applied edit to bowling.js  
```

> test
> jest ./*

FAIL ./bowling.spec.js
  Bowling
    Check game can be scored correctly.
      ✓ should be able to score a game with all zeros (2 ms)
      ✓ should be able to score a game with no strikes or spares (1 ms)
      ✓ a spare followed by zeros is worth ten points (1 ms)
      ✓ points scored in the roll after a spare are counted twice
      ✕ consecutive spares each get a one roll bonus
      ✕ a spare in the last frame gets a one roll bonus that is counted once
      ✓ a strike earns ten points in a frame with a single roll
      ✓ points scored in the two rolls after a strike are counted twice as a bonus
      ✓ consecutive strikes each get the two roll bonus (1 ms)
      ✕ a strike in the last frame gets a two roll bonuses that is counted once
      ✕ rolling a spare with the two roll bonus does not get a bonus roll
      ✕ strikes with the two roll bonus do not get bonus rolls
      ✕ a strike with the one roll bonus after a spare in the last frame does not get a bonus
      ✓ all strikes is a perfect game (1 ms)
    Check game rules.
      ✕ rolls cannot score negative points (12 ms)
      ✕ a roll cannot score more than 10 points (1 ms)
      ✕ two rolls in a frame cannot score more than 10 points (1 ms)
      ✕ bonus roll after a strike in the last frame cannot score more than 10 points (2 ms)
      ✕ two bonus rolls after a strike in the last frame cannot score more than 10 points (1 ms)
      ✕ two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike
      ✕ the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike (2 ms)
      ✕ second bonus roll after a strike in the last frame cannot score more than 10 points (1 ms)
      ✕ an unstarted game cannot be scored (1 ms)
      ✕ an incomplete game cannot be scored (2 ms)
      ✕ cannot roll if game already has ten frames (1 ms)
      ✕ bonus rolls for a strike in the last frame must be rolled before score can be calculated
      ✕ both bonus rolls for a strike in the last frame must be rolled before score can be calculated (1 ms)
      ✕ bonus roll for a spare in the last frame must be rolled before score can be calculated
      ✕ cannot roll after bonus roll for spare
      ✕ cannot roll after bonus rolls for strike

  ● Bowling › Check game can be scored correctly. › consecutive spares each get a one roll bonus

    A frame cannot knock down more than 10 pins

      17 |       this.#assertFrameNotFull(rollNumber);
      18 |     } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {
    > 19 |       throw new Error('A frame cannot knock down more than 10 pins');
         |             ^
      20 |     } else {
      21 |       this.#assertFrameNotFull(rollNumber);
      22 |     }

      at Bowling.roll (bowling.js:19:13)
      at roll (bowling.spec.js:55:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:54:13)

  ● Bowling › Check game can be scored correctly. › a spare in the last frame gets a one roll bonus that is counted once

    The game already has 10 frames

      61 |
      62 |     if (frame >= 10) {
    > 63 |       throw new Error('The game already has 10 frames');
         |             ^
      64 |     }
      65 |
      66 |     // Frames 1-9 take at most two rolls, the tenth takes three.

      at Bowling.#assertFrameNotFull (bowling.js:63:13)
      at Bowling.roll (bowling.js:21:31)
      at roll (bowling.spec.js:66:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:65:13)

  ● Bowling › Check game can be scored correctly. › a strike in the last frame gets a two roll bonuses that is counted once

    The game already has 10 frames

      61 |
      62 |     if (frame >= 10) {
    > 63 |       throw new Error('The game already has 10 frames');
         |             ^
      64 |     }
      65 |
      66 |     // Frames 1-9 take at most two rolls, the tenth takes three.

      at Bowling.#assertFrameNotFull (bowling.js:63:13)
      at Bowling.roll (bowling.js:21:31)
      at roll (bowling.spec.js:104:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:103:13)

  ● Bowling › Check game can be scored correctly. › rolling a spare with the two roll bonus does not get a bonus roll

    The game already has 10 frames

      61 |
      62 |     if (frame >= 10) {
    > 63 |       throw new Error('The game already has 10 frames');
         |             ^
      64 |     }
      65 |
      66 |     // Frames 1-9 take at most two rolls, the tenth takes three.

      at Bowling.#assertFrameNotFull (bowling.js:63:13)
      at Bowling.roll (bowling.js:21:31)
      at roll (bowling.spec.js:115:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:114:13)

  ● Bowling › Check game can be scored correctly. › strikes with the two roll bonus do not get bonus rolls

    The game already has 10 frames

      61 |
      62 |     if (frame >= 10) {
    > 63 |       throw new Error('The game already has 10 frames');
         |             ^
      64 |     }
      65 |
      66 |     // Frames 1-9 take at most two rolls, the tenth takes three.

      at Bowling.#assertFrameNotFull (bowling.js:63:13)
      at Bowling.roll (bowling.js:17:31)
      at roll (bowling.spec.js:126:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:125:13)

  ● Bowling › Check game can be scored correctly. › a strike with the one roll bonus after a spare in the last frame does not get a bonus

    A frame cannot knock down more than 10 pins

      17 |       this.#assertFrameNotFull(rollNumber);
      18 |     } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {
    > 19 |       throw new Error('A frame cannot knock down more than 10 pins');
         |             ^
      20 |     } else {
      21 |       this.#assertFrameNotFull(rollNumber);
      22 |     }

      at Bowling.roll (bowling.js:19:13)
      at roll (bowling.spec.js:137:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:136:13)

  ● Bowling › Check game rules. › rolls cannot score negative points

    expect(received).toThrow(expected)

    Expected message: "Negative roll is invalid"
    Received message: "Rolls must be a whole number of pins between 0 and 10"

           8 |   roll(pins) {
           9 |     if (!Number.isInteger(pins) || pins < 0 || pins > 10) {
        > 10 |       throw new Error('Rolls must be a whole number of pins between 0 and 10');
             |             ^
          11 |     }
          12 |
          13 |     const rollNumber = this.#rolls.length;

      at Bowling.roll (bowling.js:10:13)
      at roll (bowling.spec.js:156:17)
      at Object.toThrow (bowling.spec.js:157:10)
      at Object.toThrow (bowling.spec.js:157:10)

  ● Bowling › Check game rules. › a roll cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "Rolls must be a whole number of pins between 0 and 10"

           8 |   roll(pins) {
           9 |     if (!Number.isInteger(pins) || pins < 0 || pins > 10) {
        > 10 |       throw new Error('Rolls must be a whole number of pins between 0 and 10');
             |             ^
          11 |     }
          12 |
          13 |     const rollNumber = this.#rolls.length;

      at Bowling.roll (bowling.js:10:13)
      at roll (bowling.spec.js:163:17)
      at Object.toThrow (bowling.spec.js:164:10)
      at Object.toThrow (bowling.spec.js:164:10)

  ● Bowling › Check game rules. › two rolls in a frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "A frame cannot knock down more than 10 pins"

          17 |       this.#assertFrameNotFull(rollNumber);
          18 |     } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {
        > 19 |       throw new Error('A frame cannot knock down more than 10 pins');
             |             ^
          20 |     } else {
          21 |       this.#assertFrameNotFull(rollNumber);
          22 |     }

      at Bowling.roll (bowling.js:19:13)
      at roll (bowling.spec.js:171:17)
      at Object.toThrow (bowling.spec.js:172:10)
      at Object.toThrow (bowling.spec.js:172:10)

  ● Bowling › Check game rules. › bonus roll after a strike in the last frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "Rolls must be a whole number of pins between 0 and 10"

           8 |   roll(pins) {
           9 |     if (!Number.isInteger(pins) || pins < 0 || pins > 10) {
        > 10 |       throw new Error('Rolls must be a whole number of pins between 0 and 10');
             |             ^
          11 |     }
          12 |
          13 |     const rollNumber = this.#rolls.length;

      at Bowling.roll (bowling.js:10:13)
      at roll (bowling.spec.js:182:17)
      at Object.toThrow (bowling.spec.js:183:10)
      at Object.toThrow (bowling.spec.js:183:10)

  ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "A frame cannot knock down more than 10 pins"

          17 |       this.#assertFrameNotFull(rollNumber);
          18 |     } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {
        > 19 |       throw new Error('A frame cannot knock down more than 10 pins');
             |             ^
          20 |     } else {
          21 |       this.#assertFrameNotFull(rollNumber);
          22 |     }

      at Bowling.roll (bowling.js:19:13)
      at roll (bowling.spec.js:195:17)
      at Object.toThrow (bowling.spec.js:196:10)
      at Object.toThrow (bowling.spec.js:196:10)

  ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike

    The game already has 10 frames

      61 |
      62 |     if (frame >= 10) {
    > 63 |       throw new Error('The game already has 10 frames');
         |             ^
      64 |     }
      65 |
      66 |     // Frames 1-9 take at most two rolls, the tenth takes three.

      at Bowling.#assertFrameNotFull (bowling.js:63:13)
      at Bowling.roll (bowling.js:17:31)
      at roll (bowling.spec.js:205:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:204:13)

  ● Bowling › Check game rules. › the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "A frame cannot knock down more than 10 pins"

          17 |       this.#assertFrameNotFull(rollNumber);
          18 |     } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {
        > 19 |       throw new Error('A frame cannot knock down more than 10 pins');
             |             ^
          20 |     } else {
          21 |       this.#assertFrameNotFull(rollNumber);
          22 |     }

      at Bowling.roll (bowling.js:19:13)
      at roll (bowling.spec.js:219:17)
      at Object.toThrow (bowling.spec.js:220:10)
      at Object.toThrow (bowling.spec.js:220:10)

  ● Bowling › Check game rules. › second bonus roll after a strike in the last frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "Rolls must be a whole number of pins between 0 and 10"

           8 |   roll(pins) {
           9 |     if (!Number.isInteger(pins) || pins < 0 || pins > 10) {
        > 10 |       throw new Error('Rolls must be a whole number of pins between 0 and 10');
             |             ^
          11 |     }
          12 |
          13 |     const rollNumber = this.#rolls.length;

      at Bowling.roll (bowling.js:10:13)
      at roll (bowling.spec.js:232:17)
      at Object.toThrow (bowling.spec.js:233:10)
      at Object.toThrow (bowling.spec.js:233:10)

  ● Bowling › Check game rules. › an unstarted game cannot be scored

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"
    Received message: "Check score of a completed game only"

          27 |   score() {
          28 |     if (this.#rolls.length < 10) {
        > 29 |       throw new Error('Check score of a completed game only');
             |             ^
          30 |     }
          31 |
          32 |     let total = 0;

      at Bowling.score (bowling.js:29:13)
      at score (bowling.spec.js:239:17)
      at Object.toThrow (bowling.spec.js:240:10)
      at Object.toThrow (bowling.spec.js:240:10)

  ● Bowling › Check game rules. › an incomplete game cannot be scored

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"
    Received message: "Check score of a completed game only"

          27 |   score() {
          28 |     if (this.#rolls.length < 10) {
        > 29 |       throw new Error('Check score of a completed game only');
             |             ^
          30 |     }
          31 |
          32 |     let total = 0;

      at Bowling.score (bowling.js:29:13)
      at score (bowling.spec.js:250:17)
      at Object.toThrow (bowling.spec.js:251:10)
      at Object.toThrow (bowling.spec.js:251:10)

  ● Bowling › Check game rules. › cannot roll if game already has ten frames

    expect(received).toThrow(expected)

    Expected message: "Cannot roll after game is over"
    Received message: "The game already has 10 frames"

          61 |
          62 |     if (frame >= 10) {
        > 63 |       throw new Error('The game already has 10 frames');
             |             ^
          64 |     }
          65 |
          66 |     // Frames 1-9 take at most two rolls, the tenth takes three.

      at Bowling.#assertFrameNotFull (bowling.js:63:13)
      at Bowling.roll (bowling.js:21:31)
      at roll (bowling.spec.js:263:17)
      at Object.toThrow (bowling.spec.js:264:10)
      at Object.toThrow (bowling.spec.js:264:10)

  ● Bowling › Check game rules. › bonus rolls for a strike in the last frame must be rolled before score can be calculated

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"

    Received function did not throw

      273 |       expect(() => {
      274 |         bowling.score();
    > 275 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));
          |          ^
      276 |     });
      277 |
      278 |     test('both bonus rolls for a strike in the last frame must be rolled before score can be calculated', () => {

      at Object.toThrow (bowling.spec.js:275:10)

  ● Bowling › Check game rules. › both bonus rolls for a strike in the last frame must be rolled before score can be calculated

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"

    Received function did not throw

      286 |       expect(() => {
      287 |         bowling.score();
    > 288 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));
          |          ^
      289 |     });
      290 |
      291 |     test('bonus roll for a spare in the last frame must be rolled before score can be calculated', () => {

      at Object.toThrow (bowling.spec.js:288:10)

  ● Bowling › Check game rules. › bonus roll for a spare in the last frame must be rolled before score can be calculated

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"

    Received function did not throw

      299 |       expect(() => {
      300 |         bowling.score();
    > 301 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));
          |          ^
      302 |     });
      303 |
      304 |     test('cannot roll after bonus roll for spare', () => {

      at Object.toThrow (bowling.spec.js:301:10)

  ● Bowling › Check game rules. › cannot roll after bonus roll for spare

    The game already has 10 frames

      61 |
      62 |     if (frame >= 10) {
    > 63 |       throw new Error('The game already has 10 frames');
         |             ^
      64 |     }
      65 |
      66 |     // Frames 1-9 take at most two rolls, the tenth takes three.

      at Bowling.#assertFrameNotFull (bowling.js:63:13)
      at Bowling.roll (bowling.js:21:31)
      at roll (bowling.spec.js:310:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:309:13)

  ● Bowling › Check game rules. › cannot roll after bonus rolls for strike

    The game already has 10 frames

      61 |
      62 |     if (frame >= 10) {
    > 63 |       throw new Error('The game already has 10 frames');
         |             ^
      64 |     }
      65 |
      66 |     // Frames 1-9 take at most two rolls, the tenth takes three.

      at Bowling.#assertFrameNotFull (bowling.js:63:13)
      at Bowling.roll (bowling.js:21:31)
      at roll (bowling.spec.js:323:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:322:13)

Test Suites: 1 failed, 1 total
Tests:       22 failed, 8 passed, 30 total
Snapshots:   0 total
Time:        0.609 s
Ran all test suites matching ./LICENSE|./babel.config.js|./bowling.js|./bowling.spec.js|./node_modules|./package-lock.json|./package.json.

```
####   
#### > test  
#### > jest ./*  
####   
#### FAIL ./bowling.spec.js  
####   Bowling  
####     Check game can be scored correctly.  
####       ✓ should be able to score a game with all zeros (2 ms)  
####       ✓ should be able to score a game with no strikes or spares (1 ms)  
####       ✓ a spare followed by zeros is worth ten points (1 ms)  
####       ✓ points scored in the roll after a spare are counted twice  
####       ✕ consecutive spares each get a one roll bonus  
####       ✕ a spare in the last frame gets a one roll bonus that is counted once  
####       ✓ a strike earns ten points in a frame with a single roll  
####       ✓ points scored in the two rolls after a strike are counted twice as a bonus  
####       ✓ consecutive strikes each get the two roll bonus (1 ms)  
####       ✕ a strike in the last frame gets a two roll bonuses that is counted once  
####       ✕ rolling a spare with the two roll bonus does not get a bonus roll  
####       ✕ strikes with the two roll bonus do not get bonus rolls  
####       ✕ a strike with the one roll bonus after a spare in the last frame does not get a bonus  
####       ✓ all strikes is a perfect game (1 ms)  
####     Check game rules.  
####       ✕ rolls cannot score negative points (12 ms)  
####       ✕ a roll cannot score more than 10 points (1 ms)  
####       ✕ two rolls in a frame cannot score more than 10 points (1 ms)  
####       ✕ bonus roll after a strike in the last frame cannot score more than 10 points (2 ms)  
####       ✕ two bonus rolls after a strike in the last frame cannot score more than 10 points (1 ms)  
####       ✕ two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike  
####       ✕ the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike (2 ms)  
####       ✕ second bonus roll after a strike in the last frame cannot score more than 10 points (1 ms)  
####       ✕ an unstarted game cannot be scored (1 ms)  
####       ✕ an incomplete game cannot be scored (2 ms)  
####       ✕ cannot roll if game already has ten frames (1 ms)  
####       ✕ bonus rolls for a strike in the last frame must be rolled before score can be calculated  
####       ✕ both bonus rolls for a strike in the last frame must be rolled before score can be calculated (1 ms)  
####       ✕ bonus roll for a spare in the last frame must be rolled before score can be calculated  
####       ✕ cannot roll after bonus roll for spare  
####       ✕ cannot roll after bonus rolls for strike  
####   
####   ● Bowling › Check game can be scored correctly. › consecutive spares each get a one roll bonus  
####   
####     A frame cannot knock down more than 10 pins  
####   
####       17 |       this.#assertFrameNotFull(rollNumber);  
####       18 |     } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {  
####     > 19 |       throw new Error('A frame cannot knock down more than 10 pins');  
####          |             ^  
####       20 |     } else {  
####       21 |       this.#assertFrameNotFull(rollNumber);  
####       22 |     }  
####   
####       at Bowling.roll (bowling.js:19:13)  
####       at roll (bowling.spec.js:55:17)  
####           at Array.forEach (<anonymous>)  
####       at Object.forEach (bowling.spec.js:54:13)  
####   
####   ● Bowling › Check game can be scored correctly. › a spare in the last frame gets a one roll bonus that is counted once  
####   
####     The game already has 10 frames  
####   
####       61 |  
####       62 |     if (frame >= 10) {  
####     > 63 |       throw new Error('The game already has 10 frames');  
####          |             ^  
####       64 |     }  
####       65 |  
####       66 |     // Frames 1-9 take at most two rolls, the tenth takes three.  
####   
####       at Bowling.#assertFrameNotFull (bowling.js:63:13)  
####       at Bowling.roll (bowling.js:21:31)  
####       at roll (bowling.spec.js:66:17)  
####           at Array.forEach (<anonymous>)  
####       at Object.forEach (bowling.spec.js:65:13)  
####   
####   ● Bowling › Check game can be scored correctly. › a strike in the last frame gets a two roll bonuses that is counted once  
####   
####     The game already has 10 frames  
####   
####       61 |  
####       62 |     if (frame >= 10) {  
####     > 63 |       throw new Error('The game already has 10 frames');  
####          |             ^  
####       64 |     }  
####       65 |  
####       66 |     // Frames 1-9 take at most two rolls, the tenth takes three.  
####   
####       at Bowling.#assertFrameNotFull (bowling.js:63:13)  
####       at Bowling.roll (bowling.js:21:31)  
####       at roll (bowling.spec.js:104:17)  
####           at Array.forEach (<anonymous>)  
####       at Object.forEach (bowling.spec.js:103:13)  
####   
####   ● Bowling › Check game can be scored correctly. › rolling a spare with the two roll bonus does not get a bonus roll  
####   
####     The game already has 10 frames  
####   
####       61 |  
####       62 |     if (frame >= 10) {  
####     > 63 |       throw new Error('The game already has 10 frames');  
####          |             ^  
####       64 |     }  
####       65 |  
####       66 |     // Frames 1-9 take at most two rolls, the tenth takes three.  
####   
####       at Bowling.#assertFrameNotFull (bowling.js:63:13)  
####       at Bowling.roll (bowling.js:21:31)  
####       at roll (bowling.spec.js:115:17)  
####           at Array.forEach (<anonymous>)  
####       at Object.forEach (bowling.spec.js:114:13)  
####   
####   ● Bowling › Check game can be scored correctly. › strikes with the two roll bonus do not get bonus rolls  
####   
####     The game already has 10 frames  
####   
####       61 |  
####       62 |     if (frame >= 10) {  
####     > 63 |       throw new Error('The game already has 10 frames');  
####          |             ^  
####       64 |     }  
####       65 |  
####       66 |     // Frames 1-9 take at most two rolls, the tenth takes three.  
####   
####       at Bowling.#assertFrameNotFull (bowling.js:63:13)  
####       at Bowling.roll (bowling.js:17:31)  
####       at roll (bowling.spec.js:126:17)  
####           at Array.forEach (<anonymous>)  
####       at Object.forEach (bowling.spec.js:125:13)  
####   
####   ● Bowling › Check game can be scored correctly. › a strike with the one roll bonus after a spare in the last frame does not get a bonus  
####   
####     A frame cannot knock down more than 10 pins  
####   
####       17 |       this.#assertFrameNotFull(rollNumber);  
####       18 |     } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {  
####     > 19 |       throw new Error('A frame cannot knock down more than 10 pins');  
####          |             ^  
####       20 |     } else {  
####       21 |       this.#assertFrameNotFull(rollNumber);  
####       22 |     }  
####   
####       at Bowling.roll (bowling.js:19:13)  
####       at roll (bowling.spec.js:137:17)  
####           at Array.forEach (<anonymous>)  
####       at Object.forEach (bowling.spec.js:136:13)  
####   
####   ● Bowling › Check game rules. › rolls cannot score negative points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Negative roll is invalid"  
####     Received message: "Rolls must be a whole number of pins between 0 and 10"  
####   
####            8 |   roll(pins) {  
####            9 |     if (!Number.isInteger(pins) || pins < 0 || pins > 10) {  
####         > 10 |       throw new Error('Rolls must be a whole number of pins between 0 and 10');  
####              |             ^  
####           11 |     }  
####           12 |  
####           13 |     const rollNumber = this.#rolls.length;  
####   
####       at Bowling.roll (bowling.js:10:13)  
####       at roll (bowling.spec.js:156:17)  
####       at Object.toThrow (bowling.spec.js:157:10)  
####       at Object.toThrow (bowling.spec.js:157:10)  
####   
####   ● Bowling › Check game rules. › a roll cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "Rolls must be a whole number of pins between 0 and 10"  
####   
####            8 |   roll(pins) {  
####            9 |     if (!Number.isInteger(pins) || pins < 0 || pins > 10) {  
####         > 10 |       throw new Error('Rolls must be a whole number of pins between 0 and 10');  
####              |             ^  
####           11 |     }  
####           12 |  
####           13 |     const rollNumber = this.#rolls.length;  
####   
####       at Bowling.roll (bowling.js:10:13)  
####       at roll (bowling.spec.js:163:17)  
####       at Object.toThrow (bowling.spec.js:164:10)  
####       at Object.toThrow (bowling.spec.js:164:10)  
####   
####   ● Bowling › Check game rules. › two rolls in a frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "A frame cannot knock down more than 10 pins"  
####   
####           17 |       this.#assertFrameNotFull(rollNumber);  
####           18 |     } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {  
####         > 19 |       throw new Error('A frame cannot knock down more than 10 pins');  
####              |             ^  
####           20 |     } else {  
####           21 |       this.#assertFrameNotFull(rollNumber);  
####           22 |     }  
####   
####       at Bowling.roll (bowling.js:19:13)  
####       at roll (bowling.spec.js:171:17)  
####       at Object.toThrow (bowling.spec.js:172:10)  
####       at Object.toThrow (bowling.spec.js:172:10)  
####   
####   ● Bowling › Check game rules. › bonus roll after a strike in the last frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "Rolls must be a whole number of pins between 0 and 10"  
####   
####            8 |   roll(pins) {  
####            9 |     if (!Number.isInteger(pins) || pins < 0 || pins > 10) {  
####         > 10 |       throw new Error('Rolls must be a whole number of pins between 0 and 10');  
####              |             ^  
####           11 |     }  
####           12 |  
####           13 |     const rollNumber = this.#rolls.length;  
####   
####       at Bowling.roll (bowling.js:10:13)  
####       at roll (bowling.spec.js:182:17)  
####       at Object.toThrow (bowling.spec.js:183:10)  
####       at Object.toThrow (bowling.spec.js:183:10)  
####   
####   ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "A frame cannot knock down more than 10 pins"  
####   
####           17 |       this.#assertFrameNotFull(rollNumber);  
####           18 |     } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {  
####         > 19 |       throw new Error('A frame cannot knock down more than 10 pins');  
####              |             ^  
####           20 |     } else {  
####           21 |       this.#assertFrameNotFull(rollNumber);  
####           22 |     }  
####   
####       at Bowling.roll (bowling.js:19:13)  
####       at roll (bowling.spec.js:195:17)  
####       at Object.toThrow (bowling.spec.js:196:10)  
####       at Object.toThrow (bowling.spec.js:196:10)  
####   
####   ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike  
####   
####     The game already has 10 frames  
####   
####       61 |  
####       62 |     if (frame >= 10) {  
####     > 63 |       throw new Error('The game already has 10 frames');  
####          |             ^  
####       64 |     }  
####       65 |  
####       66 |     // Frames 1-9 take at most two rolls, the tenth takes three.  
####   
####       at Bowling.#assertFrameNotFull (bowling.js:63:13)  
####       at Bowling.roll (bowling.js:17:31)  
####       at roll (bowling.spec.js:205:17)  
####           at Array.forEach (<anonymous>)  
####       at Object.forEach (bowling.spec.js:204:13)  
####   
####   ● Bowling › Check game rules. › the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "A frame cannot knock down more than 10 pins"  
####   
####           17 |       this.#assertFrameNotFull(rollNumber);  
####           18 |     } else if (rollNumber > 0 && this.#rolls[rollNumber - 1] + pins > 10) {  
####         > 19 |       throw new Error('A frame cannot knock down more than 10 pins');  
####              |             ^  
####           20 |     } else {  
####           21 |       this.#assertFrameNotFull(rollNumber);  
####           22 |     }  
####   
####       at Bowling.roll (bowling.js:19:13)  
####       at roll (bowling.spec.js:219:17)  
####       at Object.toThrow (bowling.spec.js:220:10)  
####       at Object.toThrow (bowling.spec.js:220:10)  
####   
####   ● Bowling › Check game rules. › second bonus roll after a strike in the last frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "Rolls must be a whole number of pins between 0 and 10"  
####   
####            8 |   roll(pins) {  
####            9 |     if (!Number.isInteger(pins) || pins < 0 || pins > 10) {  
####         > 10 |       throw new Error('Rolls must be a whole number of pins between 0 and 10');  
####              |             ^  
####           11 |     }  
####           12 |  
####           13 |     const rollNumber = this.#rolls.length;  
####   
####       at Bowling.roll (bowling.js:10:13)  
####       at roll (bowling.spec.js:232:17)  
####       at Object.toThrow (bowling.spec.js:233:10)  
####       at Object.toThrow (bowling.spec.js:233:10)  
####   
####   ● Bowling › Check game rules. › an unstarted game cannot be scored  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####     Received message: "Check score of a completed game only"  
####   
####           27 |   score() {  
####           28 |     if (this.#rolls.length < 10) {  
####         > 29 |       throw new Error('Check score of a completed game only');  
####              |             ^  
####           30 |     }  
####           31 |  
####           32 |     let total = 0;  
####   
####       at Bowling.score (bowling.js:29:13)  
####       at score (bowling.spec.js:239:17)  
####       at Object.toThrow (bowling.spec.js:240:10)  
####       at Object.toThrow (bowling.spec.js:240:10)  
####   
####   ● Bowling › Check game rules. › an incomplete game cannot be scored  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####     Received message: "Check score of a completed game only"  
####   
####           27 |   score() {  
####           28 |     if (this.#rolls.length < 10) {  
####         > 29 |       throw new Error('Check score of a completed game only');  
####              |             ^  
####           30 |     }  
####           31 |  
####           32 |     let total = 0;  
####   
####       at Bowling.score (bowling.js:29:13)  
####       at score (bowling.spec.js:250:17)  
####       at Object.toThrow (bowling.spec.js:251:10)  
####       at Object.toThrow (bowling.spec.js:251:10)  
####   
####   ● Bowling › Check game rules. › cannot roll if game already has ten frames  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Cannot roll after game is over"  
####     Received message: "The game already has 10 frames"  
####   
####           61 |  
####           62 |     if (frame >= 10) {  
####         > 63 |       throw new Error('The game already has 10 frames');  
####              |             ^  
####           64 |     }  
####           65 |  
####           66 |     // Frames 1-9 take at most two rolls, the tenth takes three.  
####   
####       at Bowling.#assertFrameNotFull (bowling.js:63:13)  
####       at Bowling.roll (bowling.js:21:31)  
####       at roll (bowling.spec.js:263:17)  
####       at Object.toThrow (bowling.spec.js:264:10)  
####       at Object.toThrow (bowling.spec.js:264:10)  
####   
####   ● Bowling › Check game rules. › bonus rolls for a strike in the last frame must be rolled before score can be calculated  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####   
####     Received function did not throw  
####   
####       273 |       expect(() => {  
####       274 |         bowling.score();  
####     > 275 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));  
####           |          ^  
####       276 |     });  
####       277 |  
####       278 |     test('both bonus rolls for a strike in the last frame must be rolled before score can be calculated', () => {  
####   
####       at Object.toThrow (bowling.spec.js:275:10)  
####   
####   ● Bowling › Check game rules. › both bonus rolls for a strike in the last frame must be rolled before score can be calculated  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####   
####     Received function did not throw  
####   
####       286 |       expect(() => {  
####       287 |         bowling.score();  
####     > 288 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));  
####           |          ^  
####       289 |     });  
####       290 |  
####       291 |     test('bonus roll for a spare in the last frame must be rolled before score can be calculated', () => {  
####   
####       at Object.toThrow (bowling.spec.js:288:10)  
####   
####   ● Bowling › Check game rules. › bonus roll for a spare in the last frame must be rolled before score can be calculated  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####   
####     Received function did not throw  
####   
####       299 |       expect(() => {  
####       300 |         bowling.score();  
####     > 301 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));  
####           |          ^  
####       302 |     });  
####       303 |  
####       304 |     test('cannot roll after bonus roll for spare', () => {  
####   
####       at Object.toThrow (bowling.spec.js:301:10)  
####   
####   ● Bowling › Check game rules. › cannot roll after bonus roll for spare  
####   
####     The game already has 10 frames  
####   
####       61 |  
####       62 |     if (frame >= 10) {  
####     > 63 |       throw new Error('The game already has 10 frames');  
####          |             ^  
####       64 |     }  
####       65 |  
####       66 |     // Frames 1-9 take at most two rolls, the tenth takes three.  
####   
####       at Bowling.#assertFrameNotFull (bowling.js:63:13)  
####       at Bowling.roll (bowling.js:21:31)  
####       at roll (bowling.spec.js:310:17)  
####           at Array.forEach (<anonymous>)  
####       at Object.forEach (bowling.spec.js:309:13)  
####   
####   ● Bowling › Check game rules. › cannot roll after bonus rolls for strike  
####   
####     The game already has 10 frames  
####   
####       61 |  
####       62 |     if (frame >= 10) {  
####     > 63 |       throw new Error('The game already has 10 frames');  
####          |             ^  
####       64 |     }  
####       65 |  
####       66 |     // Frames 1-9 take at most two rolls, the tenth takes three.  
####   
####       at Bowling.#assertFrameNotFull (bowling.js:63:13)  
####       at Bowling.roll (bowling.js:21:31)  
####       at roll (bowling.spec.js:323:17)  
####           at Array.forEach (<anonymous>)  
####       at Object.forEach (bowling.spec.js:322:13)  
####   
#### Test Suites: 1 failed, 1 total  
#### Tests:       22 failed, 8 passed, 30 total  
#### Snapshots:   0 total  
#### Time:        0.609 s  
#### Ran all test suites matching ./LICENSE|./babel.config.js|./bowling.js|./bowling.spec.js|./node_modules|./package-lock.json|./package.json.  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in bowling.js to resolve the errors.  

The failures come from three things: the frame-tracking logic (my `Math.floor(rollNumber / 2)` assumed every frame took exactly two rolls, so it broke after any strike), the error messages, and `score()` not verifying the game is actually complete.

I rewrote `roll()` to track the current frame index and the rolls within it explicitly, and added a `#isGameOver()` check that `score()` uses so incomplete tenth frames are rejected.

bowling.js
```
//
// Solution for the 'Bowling' exercise.
//

const NEGATIVE_ROLL = 'Negative roll is invalid';
const TOO_MANY_PINS = 'Pin count exceeds pins on the lane';
const GAME_OVER = 'Cannot roll after game is over';
const INCOMPLETE_GAME = 'Score cannot be taken until the end of the game';

export class Bowling {
  #rolls = [];
  #frame = 0;
  #rollsInFrame = 0;

  roll(pins) {
    if (!Number.isInteger(pins) || pins < 0) {
      throw new Error(NEGATIVE_ROLL);
    }

    if (pins > 10) {
      throw new Error(TOO_MANY_PINS);
    }

    if (this.#isGameOver()) {
      throw new Error(GAME_OVER);
    }

    const isTenthFrame = this.#frame === 9;
    const previousInFrame = this.#rollsInFrame > 0 ? this.#rolls[this.#rolls.length - 1] : 0;

    if (this.#rollsInFrame > 0 && previousInFrame + pins > 10) {
      throw new Error(TOO_MANY_PINS);
    }

    this.#rolls.push(pins);
    this.#rollsInFrame += 1;

    if (pins === 10) {
      // A strike ends the frame straight away.
      this.#advanceFrame();
    } else if (this.#rollsInFrame === 2) {
      this.#advanceFrame();
    } else if (isTenthFrame) {
      // A spare in the tenth frame earns one fill ball.
      this.#rollsInFrame = 0;
    }
  }

  score() {
    if (!this.#isGameOver()) {
      throw new Error(INCOMPLETE_GAME);
    }

    let total = 0;
    let rollNumber = 0;

    for (let frame = 0; frame < 10; frame += 1) {
      if (this.#rolls[rollNumber] === 10) {
        // Strike: 10 plus the next two rolls.
        total += 10 + (this.#rolls[rollNumber + 1] ?? 0) + (this.#rolls[rollNumber + 2] ?? 0);
        rollNumber += 1;
      } else {
        const first = this.#rolls[rollNumber] ?? 0;
        const second = this.#rolls[rollNumber + 1] ?? 0;

        if (first + second === 10) {
          // Spare: 10 plus the next roll.
          total += 10 + (this.#rolls[rollNumber + 2] ?? 0);
        } else {
          // Open frame: just the pins knocked down.
          total += first + second;
        }

        rollNumber += 2;
      }
    }

    return total;
  }

  #advanceFrame() {
    this.#frame += 1;
    this.#rollsInFrame = 0;
  }

  #isGameOver() {
    if (this.#frame < 9) {
      return false;
    }

    if (this.#frame > 9) {
      return true;
    }

    // Tenth frame: a strike needs two fill balls, anything else needs one.
    const first = this.#rolls[this.#rolls.length - this.#rollsInFrame] ?? 0;

    if (this.#rollsInFrame === 0) {
      return false;
    }

    return first === 10 ? this.#rollsInFrame === 3 : this.#rollsInFrame === 2;
  }
}
```

How the tenth frame now works: after a strike the frame stays open with `#rollsInFrame === 1`, so the next roll is a fill ball. If that fill ball is also a strike, `#rollsInFrame` resets to 0 and one more fill ball is allowed, giving `XXX`. After a spare, `#rollsInFrame` resets to 0 and exactly one fill ball is permitted. `#isGameOver()` reads the first roll of the open tenth frame off the end of the array to decide whether two or three rolls are needed, which is what makes the "must be rolled before score can be calculated" tests pass.

I have not run the suite here, so if any message strings still differ from what the tests expect, send the output and I'll adjust.

> Tokens: 8.4k sent, 1.1k received.  
> Applied edit to bowling.js  
```

> test
> jest ./*

FAIL ./bowling.spec.js
  Bowling
    Check game can be scored correctly.
      ✕ should be able to score a game with all zeros (2 ms)
      ✕ should be able to score a game with no strikes or spares
      ✕ a spare followed by zeros is worth ten points
      ✕ points scored in the roll after a spare are counted twice
      ✕ consecutive spares each get a one roll bonus (1 ms)
      ✕ a spare in the last frame gets a one roll bonus that is counted once (1 ms)
      ✕ a strike earns ten points in a frame with a single roll (1 ms)
      ✕ points scored in the two rolls after a strike are counted twice as a bonus (1 ms)
      ✕ consecutive strikes each get the two roll bonus (1 ms)
      ✕ a strike in the last frame gets a two roll bonuses that is counted once
      ✕ rolling a spare with the two roll bonus does not get a bonus roll
      ✕ strikes with the two roll bonus do not get bonus rolls
      ✓ a strike with the one roll bonus after a spare in the last frame does not get a bonus (2 ms)
      ✕ all strikes is a perfect game (1 ms)
    Check game rules.
      ✓ rolls cannot score negative points (2 ms)
      ✓ a roll cannot score more than 10 points (1 ms)
      ✓ two rolls in a frame cannot score more than 10 points
      ✓ bonus roll after a strike in the last frame cannot score more than 10 points
      ✕ two bonus rolls after a strike in the last frame cannot score more than 10 points (1 ms)
      ✕ two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike (1 ms)
      ✕ the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike
      ✕ second bonus roll after a strike in the last frame cannot score more than 10 points
      ✓ an unstarted game cannot be scored (1 ms)
      ✓ an incomplete game cannot be scored
      ✕ cannot roll if game already has ten frames (2 ms)
      ✕ bonus rolls for a strike in the last frame must be rolled before score can be calculated (1 ms)
      ✕ both bonus rolls for a strike in the last frame must be rolled before score can be calculated
      ✓ bonus roll for a spare in the last frame must be rolled before score can be calculated
      ✕ cannot roll after bonus roll for spare (1 ms)
      ✕ cannot roll after bonus rolls for strike

  ● Bowling › Check game can be scored correctly. › should be able to score a game with all zeros

    Score cannot be taken until the end of the game

      49 |   score() {
      50 |     if (!this.#isGameOver()) {
    > 51 |       throw new Error(INCOMPLETE_GAME);
         |             ^
      52 |     }
      53 |
      54 |     let total = 0;

      at Bowling.score (bowling.js:51:13)
      at Object.score (bowling.spec.js:13:22)

  ● Bowling › Check game can be scored correctly. › should be able to score a game with no strikes or spares

    Score cannot be taken until the end of the game

      49 |   score() {
      50 |     if (!this.#isGameOver()) {
    > 51 |       throw new Error(INCOMPLETE_GAME);
         |             ^
      52 |     }
      53 |
      54 |     let total = 0;

      at Bowling.score (bowling.js:51:13)
      at Object.score (bowling.spec.js:24:22)

  ● Bowling › Check game can be scored correctly. › a spare followed by zeros is worth ten points

    Score cannot be taken until the end of the game

      49 |   score() {
      50 |     if (!this.#isGameOver()) {
    > 51 |       throw new Error(INCOMPLETE_GAME);
         |             ^
      52 |     }
      53 |
      54 |     let total = 0;

      at Bowling.score (bowling.js:51:13)
      at Object.score (bowling.spec.js:35:22)

  ● Bowling › Check game can be scored correctly. › points scored in the roll after a spare are counted twice

    Score cannot be taken until the end of the game

      49 |   score() {
      50 |     if (!this.#isGameOver()) {
    > 51 |       throw new Error(INCOMPLETE_GAME);
         |             ^
      52 |     }
      53 |
      54 |     let total = 0;

      at Bowling.score (bowling.js:51:13)
      at Object.score (bowling.spec.js:46:22)

  ● Bowling › Check game can be scored correctly. › consecutive spares each get a one roll bonus

    Score cannot be taken until the end of the game

      49 |   score() {
      50 |     if (!this.#isGameOver()) {
    > 51 |       throw new Error(INCOMPLETE_GAME);
         |             ^
      52 |     }
      53 |
      54 |     let total = 0;

      at Bowling.score (bowling.js:51:13)
      at Object.score (bowling.spec.js:57:22)

  ● Bowling › Check game can be scored correctly. › a spare in the last frame gets a one roll bonus that is counted once

    Score cannot be taken until the end of the game

      49 |   score() {
      50 |     if (!this.#isGameOver()) {
    > 51 |       throw new Error(INCOMPLETE_GAME);
         |             ^
      52 |     }
      53 |
      54 |     let total = 0;

      at Bowling.score (bowling.js:51:13)
      at Object.score (bowling.spec.js:68:22)

  ● Bowling › Check game can be scored correctly. › a strike earns ten points in a frame with a single roll

    Score cannot be taken until the end of the game

      49 |   score() {
      50 |     if (!this.#isGameOver()) {
    > 51 |       throw new Error(INCOMPLETE_GAME);
         |             ^
      52 |     }
      53 |
      54 |     let total = 0;

      at Bowling.score (bowling.js:51:13)
      at Object.score (bowling.spec.js:77:22)

  ● Bowling › Check game can be scored correctly. › points scored in the two rolls after a strike are counted twice as a bonus

    Score cannot be taken until the end of the game

      49 |   score() {
      50 |     if (!this.#isGameOver()) {
    > 51 |       throw new Error(INCOMPLETE_GAME);
         |             ^
      52 |     }
      53 |
      54 |     let total = 0;

      at Bowling.score (bowling.js:51:13)
      at Object.score (bowling.spec.js:86:22)

  ● Bowling › Check game can be scored correctly. › consecutive strikes each get the two roll bonus

    Score cannot be taken until the end of the game

      49 |   score() {
      50 |     if (!this.#isGameOver()) {
    > 51 |       throw new Error(INCOMPLETE_GAME);
         |             ^
      52 |     }
      53 |
      54 |     let total = 0;

      at Bowling.score (bowling.js:51:13)
      at Object.score (bowling.spec.js:95:22)

  ● Bowling › Check game can be scored correctly. › a strike in the last frame gets a two roll bonuses that is counted once

    Cannot roll after game is over

      23 |
      24 |     if (this.#isGameOver()) {
    > 25 |       throw new Error(GAME_OVER);
         |             ^
      26 |     }
      27 |
      28 |     const isTenthFrame = this.#frame === 9;

      at Bowling.roll (bowling.js:25:13)
      at roll (bowling.spec.js:104:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:103:13)

  ● Bowling › Check game can be scored correctly. › rolling a spare with the two roll bonus does not get a bonus roll

    Cannot roll after game is over

      23 |
      24 |     if (this.#isGameOver()) {
    > 25 |       throw new Error(GAME_OVER);
         |             ^
      26 |     }
      27 |
      28 |     const isTenthFrame = this.#frame === 9;

      at Bowling.roll (bowling.js:25:13)
      at roll (bowling.spec.js:115:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:114:13)

  ● Bowling › Check game can be scored correctly. › strikes with the two roll bonus do not get bonus rolls

    Cannot roll after game is over

      23 |
      24 |     if (this.#isGameOver()) {
    > 25 |       throw new Error(GAME_OVER);
         |             ^
      26 |     }
      27 |
      28 |     const isTenthFrame = this.#frame === 9;

      at Bowling.roll (bowling.js:25:13)
      at roll (bowling.spec.js:126:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:125:13)

  ● Bowling › Check game can be scored correctly. › all strikes is a perfect game

    Cannot roll after game is over

      23 |
      24 |     if (this.#isGameOver()) {
    > 25 |       throw new Error(GAME_OVER);
         |             ^
      26 |     }
      27 |
      28 |     const isTenthFrame = this.#frame === 9;

      at Bowling.roll (bowling.js:25:13)
      at roll (bowling.spec.js:146:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:145:13)

  ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame cannot score more than 10 points

    Cannot roll after game is over

      23 |
      24 |     if (this.#isGameOver()) {
    > 25 |       throw new Error(GAME_OVER);
         |             ^
      26 |     }
      27 |
      28 |     const isTenthFrame = this.#frame === 9;

      at Bowling.roll (bowling.js:25:13)
      at roll (bowling.spec.js:192:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:191:13)

  ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike

    Cannot roll after game is over

      23 |
      24 |     if (this.#isGameOver()) {
    > 25 |       throw new Error(GAME_OVER);
         |             ^
      26 |     }
      27 |
      28 |     const isTenthFrame = this.#frame === 9;

      at Bowling.roll (bowling.js:25:13)
      at roll (bowling.spec.js:205:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:204:13)

  ● Bowling › Check game rules. › the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike

    Cannot roll after game is over

      23 |
      24 |     if (this.#isGameOver()) {
    > 25 |       throw new Error(GAME_OVER);
         |             ^
      26 |     }
      27 |
      28 |     const isTenthFrame = this.#frame === 9;

      at Bowling.roll (bowling.js:25:13)
      at roll (bowling.spec.js:216:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:215:13)

  ● Bowling › Check game rules. › second bonus roll after a strike in the last frame cannot score more than 10 points

    Cannot roll after game is over

      23 |
      24 |     if (this.#isGameOver()) {
    > 25 |       throw new Error(GAME_OVER);
         |             ^
      26 |     }
      27 |
      28 |     const isTenthFrame = this.#frame === 9;

      at Bowling.roll (bowling.js:25:13)
      at roll (bowling.spec.js:229:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:228:13)

  ● Bowling › Check game rules. › cannot roll if game already has ten frames

    expect(received).toThrow(expected)

    Expected message: "Cannot roll after game is over"

    Received function did not throw

      262 |       expect(() => {
      263 |         bowling.roll(0);
    > 264 |       }).toThrow(new Error('Cannot roll after game is over'));
          |          ^
      265 |     });
      266 |
      267 |     test('bonus rolls for a strike in the last frame must be rolled before score can be calculated', () => {

      at Object.toThrow (bowling.spec.js:264:10)

  ● Bowling › Check game rules. › bonus rolls for a strike in the last frame must be rolled before score can be calculated

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"

    Received function did not throw

      273 |       expect(() => {
      274 |         bowling.score();
    > 275 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));
          |          ^
      276 |     });
      277 |
      278 |     test('both bonus rolls for a strike in the last frame must be rolled before score can be calculated', () => {

      at Object.toThrow (bowling.spec.js:275:10)

  ● Bowling › Check game rules. › both bonus rolls for a strike in the last frame must be rolled before score can be calculated

    Cannot roll after game is over

      23 |
      24 |     if (this.#isGameOver()) {
    > 25 |       throw new Error(GAME_OVER);
         |             ^
      26 |     }
      27 |
      28 |     const isTenthFrame = this.#frame === 9;

      at Bowling.roll (bowling.js:25:13)
      at roll (bowling.spec.js:284:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:283:13)

  ● Bowling › Check game rules. › cannot roll after bonus roll for spare

    expect(received).toThrow(expected)

    Expected message: "Cannot roll after game is over"

    Received function did not throw

      312 |       expect(() => {
      313 |         bowling.roll(2);
    > 314 |       }).toThrow(new Error('Cannot roll after game is over'));
          |          ^
      315 |     });
      316 |
      317 |     test('cannot roll after bonus rolls for strike', () => {

      at Object.toThrow (bowling.spec.js:314:10)

  ● Bowling › Check game rules. › cannot roll after bonus rolls for strike

    Cannot roll after game is over

      23 |
      24 |     if (this.#isGameOver()) {
    > 25 |       throw new Error(GAME_OVER);
         |             ^
      26 |     }
      27 |
      28 |     const isTenthFrame = this.#frame === 9;

      at Bowling.roll (bowling.js:25:13)
      at roll (bowling.spec.js:323:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:322:13)

Test Suites: 1 failed, 1 total
Tests:       22 failed, 8 passed, 30 total
Snapshots:   0 total
Time:        0.56 s, estimated 1 s
Ran all test suites matching ./LICENSE|./babel.config.js|./bowling.js|./bowling.spec.js|./node_modules|./package-lock.json|./package.json.

```