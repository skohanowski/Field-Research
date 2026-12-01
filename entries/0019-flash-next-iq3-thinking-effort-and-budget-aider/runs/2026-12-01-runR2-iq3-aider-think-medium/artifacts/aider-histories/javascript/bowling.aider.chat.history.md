
# aider chat started at 2026-12-01 06:38:31

> Aider v0.86.3.dev+less  
> Model: openai/local-flash-next-iq3-vulkan with whole edit format  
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

Looking at the bowling scoring problem, I need to implement the `roll()` and `score()` methods to properly track and calculate bowling game scores according to the rules.

Key implementation details:
- Store all rolls in an array
- Validate pins (0-10), frame constraints (sum ≤ 10 within a frame unless strike), and game-over state
- Calculate score by iterating through 10 frames, handling strikes (bonus next 2 rolls), spares (bonus next 1 roll), and the special 10th frame

bowling.js
```
//
// This is only a SKELETON file for the 'Bowling' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export class Bowling {
  constructor() {
    this.rolls = [];
  }

  roll(pins) {
    if (pins < 0 || pins > 10) {
      throw new Error('Pins must be between 0 and 10');
    }

    if (this.isGameOver()) {
      throw new Error('Game is over');
    }

    this.rolls.push(pins);

    if (!this.isValid()) {
      this.rolls.pop();
      throw new Error('Pins knocked down cannot exceed 10 in a frame');
    }
  }

  isValid() {
    const rolls = this.rolls;
    let rollIndex = 0;

    for (let frame = 0; frame < 10 && rollIndex < rolls.length; frame++) {
      if (frame < 9) {
        if (rolls[rollIndex] === 10) {
          rollIndex += 1;
        } else {
          if (rollIndex + 1 < rolls.length) {
            if (rolls[rollIndex] + rolls[rollIndex + 1] > 10) {
              return false;
            }
          }
          rollIndex += 2;
        }
      } else {
        // 10th frame
        if (rolls[rollIndex] === 10) {
          if (rollIndex + 1 < rolls.length && rolls[rollIndex + 1] !== 10) {
            if (rollIndex + 2 < rolls.length) {
              if (rolls[rollIndex + 1] + rolls[rollIndex + 2] > 10) {
                return false;
              }
            }
          }
          rollIndex += 3;
        } else {
          if (rollIndex + 1 < rolls.length) {
            if (rolls[rollIndex] + rolls[rollIndex + 1] > 10) {
              return false;
            }
          }
          rollIndex += 3;
        }
      }
    }

    return true;
  }

  isGameOver() {
    const rolls = this.rolls;
    let rollIndex = 0;

    for (let frame = 0; frame < 10; frame++) {
      if (rollIndex >= rolls.length) return false;

      if (frame < 9) {
        if (rolls[rollIndex] === 10) {
          rollIndex += 1;
        } else {
          if (rollIndex + 1 >= rolls.length) return false;
          rollIndex += 2;
        }
      } else {
        // 10th frame
        if (rolls[rollIndex] === 10) {
          if (rollIndex + 2 >= rolls.length) return false;
          rollIndex += 3;
        } else {
          if (rollIndex + 1 >= rolls.length) return false;
          if (rolls[rollIndex] + rolls[rollIndex + 1] === 10) {
            if (rollIndex + 2 >= rolls.length) return false;
            rollIndex += 3;
          } else {
            rollIndex += 2;
          }
        }
      }
    }

    return true;
  }

  score() {
    if (!this.isGameOver()) {
      throw new Error('Game is not over');
    }

    let score = 0;
    let rollIndex = 0;

    for (let frame = 0; frame < 10; frame++) {
      if (this.rolls[rollIndex] === 10) {
        // Strike
        score += 10 + this.rolls[rollIndex + 1] + this.rolls[rollIndex + 2];
        rollIndex += 1;
      } else if (this.rolls[rollIndex] + this.rolls[rollIndex + 1] === 10) {
        // Spare
        score += 10 + this.rolls[rollIndex + 2];
        rollIndex += 2;
      } else {
        // Open frame
        score += this.rolls[rollIndex] + this.rolls[rollIndex + 1];
        rollIndex += 2;
      }
    }

    return score;
  }
}
```

> Tokens: 1.4k sent, 4.4k received.  
> Applied edit to bowling.js  
```

> test
> jest ./*

FAIL ./bowling.spec.js
  Bowling
    Check game can be scored correctly.
      ✓ should be able to score a game with all zeros (3 ms)
      ✓ should be able to score a game with no strikes or spares
      ✓ a spare followed by zeros is worth ten points
      ✓ points scored in the roll after a spare are counted twice (1 ms)
      ✓ consecutive spares each get a one roll bonus
      ✓ a spare in the last frame gets a one roll bonus that is counted once
      ✓ a strike earns ten points in a frame with a single roll (1 ms)
      ✓ points scored in the two rolls after a strike are counted twice as a bonus (1 ms)
      ✓ consecutive strikes each get the two roll bonus (1 ms)
      ✓ a strike in the last frame gets a two roll bonuses that is counted once
      ✓ rolling a spare with the two roll bonus does not get a bonus roll
      ✓ strikes with the two roll bonus do not get bonus rolls (1 ms)
      ✓ a strike with the one roll bonus after a spare in the last frame does not get a bonus
      ✓ all strikes is a perfect game
    Check game rules.
      ✕ rolls cannot score negative points (16 ms)
      ✕ a roll cannot score more than 10 points (2 ms)
      ✕ two rolls in a frame cannot score more than 10 points (2 ms)
      ✕ bonus roll after a strike in the last frame cannot score more than 10 points (2 ms)
      ✕ two bonus rolls after a strike in the last frame cannot score more than 10 points (2 ms)
      ✓ two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike
      ✕ the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike (2 ms)
      ✕ second bonus roll after a strike in the last frame cannot score more than 10 points (1 ms)
      ✕ an unstarted game cannot be scored (2 ms)
      ✕ an incomplete game cannot be scored (2 ms)
      ✕ cannot roll if game already has ten frames (2 ms)
      ✕ bonus rolls for a strike in the last frame must be rolled before score can be calculated (2 ms)
      ✕ both bonus rolls for a strike in the last frame must be rolled before score can be calculated (1 ms)
      ✕ bonus roll for a spare in the last frame must be rolled before score can be calculated (1 ms)
      ✕ cannot roll after bonus roll for spare (1 ms)
      ✕ cannot roll after bonus rolls for strike (1 ms)

  ● Bowling › Check game rules. › rolls cannot score negative points

    expect(received).toThrow(expected)

    Expected message: "Negative roll is invalid"
    Received message: "Pins must be between 0 and 10"

          11 |   roll(pins) {
          12 |     if (pins < 0 || pins > 10) {
        > 13 |       throw new Error('Pins must be between 0 and 10');
             |             ^
          14 |     }
          15 |
          16 |     if (this.isGameOver()) {

      at Bowling.roll (bowling.js:13:13)
      at roll (bowling.spec.js:156:17)
      at Object.toThrow (bowling.spec.js:157:10)
      at Object.toThrow (bowling.spec.js:157:10)

  ● Bowling › Check game rules. › a roll cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "Pins must be between 0 and 10"

          11 |   roll(pins) {
          12 |     if (pins < 0 || pins > 10) {
        > 13 |       throw new Error('Pins must be between 0 and 10');
             |             ^
          14 |     }
          15 |
          16 |     if (this.isGameOver()) {

      at Bowling.roll (bowling.js:13:13)
      at roll (bowling.spec.js:163:17)
      at Object.toThrow (bowling.spec.js:164:10)
      at Object.toThrow (bowling.spec.js:164:10)

  ● Bowling › Check game rules. › two rolls in a frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "Pins knocked down cannot exceed 10 in a frame"

          22 |     if (!this.isValid()) {
          23 |       this.rolls.pop();
        > 24 |       throw new Error('Pins knocked down cannot exceed 10 in a frame');
             |             ^
          25 |     }
          26 |   }
          27 |

      at Bowling.roll (bowling.js:24:13)
      at roll (bowling.spec.js:171:17)
      at Object.toThrow (bowling.spec.js:172:10)
      at Object.toThrow (bowling.spec.js:172:10)

  ● Bowling › Check game rules. › bonus roll after a strike in the last frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "Pins must be between 0 and 10"

          11 |   roll(pins) {
          12 |     if (pins < 0 || pins > 10) {
        > 13 |       throw new Error('Pins must be between 0 and 10');
             |             ^
          14 |     }
          15 |
          16 |     if (this.isGameOver()) {

      at Bowling.roll (bowling.js:13:13)
      at roll (bowling.spec.js:182:17)
      at Object.toThrow (bowling.spec.js:183:10)
      at Object.toThrow (bowling.spec.js:183:10)

  ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "Pins knocked down cannot exceed 10 in a frame"

          22 |     if (!this.isValid()) {
          23 |       this.rolls.pop();
        > 24 |       throw new Error('Pins knocked down cannot exceed 10 in a frame');
             |             ^
          25 |     }
          26 |   }
          27 |

      at Bowling.roll (bowling.js:24:13)
      at roll (bowling.spec.js:195:17)
      at Object.toThrow (bowling.spec.js:196:10)
      at Object.toThrow (bowling.spec.js:196:10)

  ● Bowling › Check game rules. › the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "Pins knocked down cannot exceed 10 in a frame"

          22 |     if (!this.isValid()) {
          23 |       this.rolls.pop();
        > 24 |       throw new Error('Pins knocked down cannot exceed 10 in a frame');
             |             ^
          25 |     }
          26 |   }
          27 |

      at Bowling.roll (bowling.js:24:13)
      at roll (bowling.spec.js:219:17)
      at Object.toThrow (bowling.spec.js:220:10)
      at Object.toThrow (bowling.spec.js:220:10)

  ● Bowling › Check game rules. › second bonus roll after a strike in the last frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"
    Received message: "Pins must be between 0 and 10"

          11 |   roll(pins) {
          12 |     if (pins < 0 || pins > 10) {
        > 13 |       throw new Error('Pins must be between 0 and 10');
             |             ^
          14 |     }
          15 |
          16 |     if (this.isGameOver()) {

      at Bowling.roll (bowling.js:13:13)
      at roll (bowling.spec.js:232:17)
      at Object.toThrow (bowling.spec.js:233:10)
      at Object.toThrow (bowling.spec.js:233:10)

  ● Bowling › Check game rules. › an unstarted game cannot be scored

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"
    Received message: "Game is not over"

          103 |   score() {
          104 |     if (!this.isGameOver()) {
        > 105 |       throw new Error('Game is not over');
              |             ^
          106 |     }
          107 |
          108 |     let score = 0;

      at Bowling.score (bowling.js:105:13)
      at score (bowling.spec.js:239:17)
      at Object.toThrow (bowling.spec.js:240:10)
      at Object.toThrow (bowling.spec.js:240:10)

  ● Bowling › Check game rules. › an incomplete game cannot be scored

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"
    Received message: "Game is not over"

          103 |   score() {
          104 |     if (!this.isGameOver()) {
        > 105 |       throw new Error('Game is not over');
              |             ^
          106 |     }
          107 |
          108 |     let score = 0;

      at Bowling.score (bowling.js:105:13)
      at score (bowling.spec.js:250:17)
      at Object.toThrow (bowling.spec.js:251:10)
      at Object.toThrow (bowling.spec.js:251:10)

  ● Bowling › Check game rules. › cannot roll if game already has ten frames

    expect(received).toThrow(expected)

    Expected message: "Cannot roll after game is over"
    Received message: "Game is over"

          15 |
          16 |     if (this.isGameOver()) {
        > 17 |       throw new Error('Game is over');
             |             ^
          18 |     }
          19 |
          20 |     this.rolls.push(pins);

      at Bowling.roll (bowling.js:17:13)
      at roll (bowling.spec.js:263:17)
      at Object.toThrow (bowling.spec.js:264:10)
      at Object.toThrow (bowling.spec.js:264:10)

  ● Bowling › Check game rules. › bonus rolls for a strike in the last frame must be rolled before score can be calculated

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"
    Received message: "Game is not over"

          103 |   score() {
          104 |     if (!this.isGameOver()) {
        > 105 |       throw new Error('Game is not over');
              |             ^
          106 |     }
          107 |
          108 |     let score = 0;

      at Bowling.score (bowling.js:105:13)
      at score (bowling.spec.js:274:17)
      at Object.toThrow (bowling.spec.js:275:10)
      at Object.toThrow (bowling.spec.js:275:10)

  ● Bowling › Check game rules. › both bonus rolls for a strike in the last frame must be rolled before score can be calculated

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"
    Received message: "Game is not over"

          103 |   score() {
          104 |     if (!this.isGameOver()) {
        > 105 |       throw new Error('Game is not over');
              |             ^
          106 |     }
          107 |
          108 |     let score = 0;

      at Bowling.score (bowling.js:105:13)
      at score (bowling.spec.js:287:17)
      at Object.toThrow (bowling.spec.js:288:10)
      at Object.toThrow (bowling.spec.js:288:10)

  ● Bowling › Check game rules. › bonus roll for a spare in the last frame must be rolled before score can be calculated

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"
    Received message: "Game is not over"

          103 |   score() {
          104 |     if (!this.isGameOver()) {
        > 105 |       throw new Error('Game is not over');
              |             ^
          106 |     }
          107 |
          108 |     let score = 0;

      at Bowling.score (bowling.js:105:13)
      at score (bowling.spec.js:300:17)
      at Object.toThrow (bowling.spec.js:301:10)
      at Object.toThrow (bowling.spec.js:301:10)

  ● Bowling › Check game rules. › cannot roll after bonus roll for spare

    expect(received).toThrow(expected)

    Expected message: "Cannot roll after game is over"
    Received message: "Game is over"

          15 |
          16 |     if (this.isGameOver()) {
        > 17 |       throw new Error('Game is over');
             |             ^
          18 |     }
          19 |
          20 |     this.rolls.push(pins);

      at Bowling.roll (bowling.js:17:13)
      at roll (bowling.spec.js:313:17)
      at Object.toThrow (bowling.spec.js:314:10)
      at Object.toThrow (bowling.spec.js:314:10)

  ● Bowling › Check game rules. › cannot roll after bonus rolls for strike

    expect(received).toThrow(expected)

    Expected message: "Cannot roll after game is over"
    Received message: "Game is over"

          15 |
          16 |     if (this.isGameOver()) {
        > 17 |       throw new Error('Game is over');
             |             ^
          18 |     }
          19 |
          20 |     this.rolls.push(pins);

      at Bowling.roll (bowling.js:17:13)
      at roll (bowling.spec.js:326:17)
      at Object.toThrow (bowling.spec.js:327:10)
      at Object.toThrow (bowling.spec.js:327:10)

Test Suites: 1 failed, 1 total
Tests:       15 failed, 15 passed, 30 total
Snapshots:   0 total
Time:        0.66 s
Ran all test suites matching ./LICENSE|./babel.config.js|./bowling.js|./bowling.spec.js|./node_modules|./package-lock.json|./package.json.

```
####   
#### > test  
#### > jest ./*  
####   
#### FAIL ./bowling.spec.js  
####   Bowling  
####     Check game can be scored correctly.  
####       ✓ should be able to score a game with all zeros (3 ms)  
####       ✓ should be able to score a game with no strikes or spares  
####       ✓ a spare followed by zeros is worth ten points  
####       ✓ points scored in the roll after a spare are counted twice (1 ms)  
####       ✓ consecutive spares each get a one roll bonus  
####       ✓ a spare in the last frame gets a one roll bonus that is counted once  
####       ✓ a strike earns ten points in a frame with a single roll (1 ms)  
####       ✓ points scored in the two rolls after a strike are counted twice as a bonus (1 ms)  
####       ✓ consecutive strikes each get the two roll bonus (1 ms)  
####       ✓ a strike in the last frame gets a two roll bonuses that is counted once  
####       ✓ rolling a spare with the two roll bonus does not get a bonus roll  
####       ✓ strikes with the two roll bonus do not get bonus rolls (1 ms)  
####       ✓ a strike with the one roll bonus after a spare in the last frame does not get a bonus  
####       ✓ all strikes is a perfect game  
####     Check game rules.  
####       ✕ rolls cannot score negative points (16 ms)  
####       ✕ a roll cannot score more than 10 points (2 ms)  
####       ✕ two rolls in a frame cannot score more than 10 points (2 ms)  
####       ✕ bonus roll after a strike in the last frame cannot score more than 10 points (2 ms)  
####       ✕ two bonus rolls after a strike in the last frame cannot score more than 10 points (2 ms)  
####       ✓ two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike  
####       ✕ the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike (2 ms)  
####       ✕ second bonus roll after a strike in the last frame cannot score more than 10 points (1 ms)  
####       ✕ an unstarted game cannot be scored (2 ms)  
####       ✕ an incomplete game cannot be scored (2 ms)  
####       ✕ cannot roll if game already has ten frames (2 ms)  
####       ✕ bonus rolls for a strike in the last frame must be rolled before score can be calculated (2 ms)  
####       ✕ both bonus rolls for a strike in the last frame must be rolled before score can be calculated (1 ms)  
####       ✕ bonus roll for a spare in the last frame must be rolled before score can be calculated (1 ms)  
####       ✕ cannot roll after bonus roll for spare (1 ms)  
####       ✕ cannot roll after bonus rolls for strike (1 ms)  
####   
####   ● Bowling › Check game rules. › rolls cannot score negative points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Negative roll is invalid"  
####     Received message: "Pins must be between 0 and 10"  
####   
####           11 |   roll(pins) {  
####           12 |     if (pins < 0 || pins > 10) {  
####         > 13 |       throw new Error('Pins must be between 0 and 10');  
####              |             ^  
####           14 |     }  
####           15 |  
####           16 |     if (this.isGameOver()) {  
####   
####       at Bowling.roll (bowling.js:13:13)  
####       at roll (bowling.spec.js:156:17)  
####       at Object.toThrow (bowling.spec.js:157:10)  
####       at Object.toThrow (bowling.spec.js:157:10)  
####   
####   ● Bowling › Check game rules. › a roll cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "Pins must be between 0 and 10"  
####   
####           11 |   roll(pins) {  
####           12 |     if (pins < 0 || pins > 10) {  
####         > 13 |       throw new Error('Pins must be between 0 and 10');  
####              |             ^  
####           14 |     }  
####           15 |  
####           16 |     if (this.isGameOver()) {  
####   
####       at Bowling.roll (bowling.js:13:13)  
####       at roll (bowling.spec.js:163:17)  
####       at Object.toThrow (bowling.spec.js:164:10)  
####       at Object.toThrow (bowling.spec.js:164:10)  
####   
####   ● Bowling › Check game rules. › two rolls in a frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "Pins knocked down cannot exceed 10 in a frame"  
####   
####           22 |     if (!this.isValid()) {  
####           23 |       this.rolls.pop();  
####         > 24 |       throw new Error('Pins knocked down cannot exceed 10 in a frame');  
####              |             ^  
####           25 |     }  
####           26 |   }  
####           27 |  
####   
####       at Bowling.roll (bowling.js:24:13)  
####       at roll (bowling.spec.js:171:17)  
####       at Object.toThrow (bowling.spec.js:172:10)  
####       at Object.toThrow (bowling.spec.js:172:10)  
####   
####   ● Bowling › Check game rules. › bonus roll after a strike in the last frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "Pins must be between 0 and 10"  
####   
####           11 |   roll(pins) {  
####           12 |     if (pins < 0 || pins > 10) {  
####         > 13 |       throw new Error('Pins must be between 0 and 10');  
####              |             ^  
####           14 |     }  
####           15 |  
####           16 |     if (this.isGameOver()) {  
####   
####       at Bowling.roll (bowling.js:13:13)  
####       at roll (bowling.spec.js:182:17)  
####       at Object.toThrow (bowling.spec.js:183:10)  
####       at Object.toThrow (bowling.spec.js:183:10)  
####   
####   ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "Pins knocked down cannot exceed 10 in a frame"  
####   
####           22 |     if (!this.isValid()) {  
####           23 |       this.rolls.pop();  
####         > 24 |       throw new Error('Pins knocked down cannot exceed 10 in a frame');  
####              |             ^  
####           25 |     }  
####           26 |   }  
####           27 |  
####   
####       at Bowling.roll (bowling.js:24:13)  
####       at roll (bowling.spec.js:195:17)  
####       at Object.toThrow (bowling.spec.js:196:10)  
####       at Object.toThrow (bowling.spec.js:196:10)  
####   
####   ● Bowling › Check game rules. › the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "Pins knocked down cannot exceed 10 in a frame"  
####   
####           22 |     if (!this.isValid()) {  
####           23 |       this.rolls.pop();  
####         > 24 |       throw new Error('Pins knocked down cannot exceed 10 in a frame');  
####              |             ^  
####           25 |     }  
####           26 |   }  
####           27 |  
####   
####       at Bowling.roll (bowling.js:24:13)  
####       at roll (bowling.spec.js:219:17)  
####       at Object.toThrow (bowling.spec.js:220:10)  
####       at Object.toThrow (bowling.spec.js:220:10)  
####   
####   ● Bowling › Check game rules. › second bonus roll after a strike in the last frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####     Received message: "Pins must be between 0 and 10"  
####   
####           11 |   roll(pins) {  
####           12 |     if (pins < 0 || pins > 10) {  
####         > 13 |       throw new Error('Pins must be between 0 and 10');  
####              |             ^  
####           14 |     }  
####           15 |  
####           16 |     if (this.isGameOver()) {  
####   
####       at Bowling.roll (bowling.js:13:13)  
####       at roll (bowling.spec.js:232:17)  
####       at Object.toThrow (bowling.spec.js:233:10)  
####       at Object.toThrow (bowling.spec.js:233:10)  
####   
####   ● Bowling › Check game rules. › an unstarted game cannot be scored  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####     Received message: "Game is not over"  
####   
####           103 |   score() {  
####           104 |     if (!this.isGameOver()) {  
####         > 105 |       throw new Error('Game is not over');  
####               |             ^  
####           106 |     }  
####           107 |  
####           108 |     let score = 0;  
####   
####       at Bowling.score (bowling.js:105:13)  
####       at score (bowling.spec.js:239:17)  
####       at Object.toThrow (bowling.spec.js:240:10)  
####       at Object.toThrow (bowling.spec.js:240:10)  
####   
####   ● Bowling › Check game rules. › an incomplete game cannot be scored  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####     Received message: "Game is not over"  
####   
####           103 |   score() {  
####           104 |     if (!this.isGameOver()) {  
####         > 105 |       throw new Error('Game is not over');  
####               |             ^  
####           106 |     }  
####           107 |  
####           108 |     let score = 0;  
####   
####       at Bowling.score (bowling.js:105:13)  
####       at score (bowling.spec.js:250:17)  
####       at Object.toThrow (bowling.spec.js:251:10)  
####       at Object.toThrow (bowling.spec.js:251:10)  
####   
####   ● Bowling › Check game rules. › cannot roll if game already has ten frames  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Cannot roll after game is over"  
####     Received message: "Game is over"  
####   
####           15 |  
####           16 |     if (this.isGameOver()) {  
####         > 17 |       throw new Error('Game is over');  
####              |             ^  
####           18 |     }  
####           19 |  
####           20 |     this.rolls.push(pins);  
####   
####       at Bowling.roll (bowling.js:17:13)  
####       at roll (bowling.spec.js:263:17)  
####       at Object.toThrow (bowling.spec.js:264:10)  
####       at Object.toThrow (bowling.spec.js:264:10)  
####   
####   ● Bowling › Check game rules. › bonus rolls for a strike in the last frame must be rolled before score can be calculated  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####     Received message: "Game is not over"  
####   
####           103 |   score() {  
####           104 |     if (!this.isGameOver()) {  
####         > 105 |       throw new Error('Game is not over');  
####               |             ^  
####           106 |     }  
####           107 |  
####           108 |     let score = 0;  
####   
####       at Bowling.score (bowling.js:105:13)  
####       at score (bowling.spec.js:274:17)  
####       at Object.toThrow (bowling.spec.js:275:10)  
####       at Object.toThrow (bowling.spec.js:275:10)  
####   
####   ● Bowling › Check game rules. › both bonus rolls for a strike in the last frame must be rolled before score can be calculated  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####     Received message: "Game is not over"  
####   
####           103 |   score() {  
####           104 |     if (!this.isGameOver()) {  
####         > 105 |       throw new Error('Game is not over');  
####               |             ^  
####           106 |     }  
####           107 |  
####           108 |     let score = 0;  
####   
####       at Bowling.score (bowling.js:105:13)  
####       at score (bowling.spec.js:287:17)  
####       at Object.toThrow (bowling.spec.js:288:10)  
####       at Object.toThrow (bowling.spec.js:288:10)  
####   
####   ● Bowling › Check game rules. › bonus roll for a spare in the last frame must be rolled before score can be calculated  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####     Received message: "Game is not over"  
####   
####           103 |   score() {  
####           104 |     if (!this.isGameOver()) {  
####         > 105 |       throw new Error('Game is not over');  
####               |             ^  
####           106 |     }  
####           107 |  
####           108 |     let score = 0;  
####   
####       at Bowling.score (bowling.js:105:13)  
####       at score (bowling.spec.js:300:17)  
####       at Object.toThrow (bowling.spec.js:301:10)  
####       at Object.toThrow (bowling.spec.js:301:10)  
####   
####   ● Bowling › Check game rules. › cannot roll after bonus roll for spare  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Cannot roll after game is over"  
####     Received message: "Game is over"  
####   
####           15 |  
####           16 |     if (this.isGameOver()) {  
####         > 17 |       throw new Error('Game is over');  
####              |             ^  
####           18 |     }  
####           19 |  
####           20 |     this.rolls.push(pins);  
####   
####       at Bowling.roll (bowling.js:17:13)  
####       at roll (bowling.spec.js:313:17)  
####       at Object.toThrow (bowling.spec.js:314:10)  
####       at Object.toThrow (bowling.spec.js:314:10)  
####   
####   ● Bowling › Check game rules. › cannot roll after bonus rolls for strike  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Cannot roll after game is over"  
####     Received message: "Game is over"  
####   
####           15 |  
####           16 |     if (this.isGameOver()) {  
####         > 17 |       throw new Error('Game is over');  
####              |             ^  
####           18 |     }  
####           19 |  
####           20 |     this.rolls.push(pins);  
####   
####       at Bowling.roll (bowling.js:17:13)  
####       at roll (bowling.spec.js:326:17)  
####       at Object.toThrow (bowling.spec.js:327:10)  
####       at Object.toThrow (bowling.spec.js:327:10)  
####   
#### Test Suites: 1 failed, 1 total  
#### Tests:       15 failed, 15 passed, 30 total  
#### Snapshots:   0 total  
#### Time:        0.66 s  
#### Ran all test suites matching ./LICENSE|./babel.config.js|./bowling.js|./bowling.spec.js|./node_modules|./package-lock.json|./package.json.  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in bowling.js to resolve the errors.  

Looking at the test failures, the issue is that the error messages don't match what the tests expect. I need to update:

1. Negative pins → `"Negative roll is invalid"`
2. Pins > 10 → `"Pin count exceeds pins on the lane"`
3. Frame sum > 10 → `"Pin count exceeds pins on the lane"`
4. Rolling after game over → `"Cannot roll after game is over"`
5. Scoring before game over → `"Score cannot be taken until the end of the game"`

bowling.js
```
//
// This is only a SKELETON file for the 'Bowling' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export class Bowling {
  constructor() {
    this.rolls = [];
  }

  roll(pins) {
    if (pins < 0) {
      throw new Error('Negative roll is invalid');
    }

    if (pins > 10) {
      throw new Error('Pin count exceeds pins on the lane');
    }

    if (this.isGameOver()) {
      throw new Error('Cannot roll after game is over');
    }

    this.rolls.push(pins);

    if (!this.isValid()) {
      this.rolls.pop();
      throw new Error('Pin count exceeds pins on the lane');
    }
  }

  isValid() {
    const rolls = this.rolls;
    let rollIndex = 0;

    for (let frame = 0; frame < 10 && rollIndex < rolls.length; frame++) {
      if (frame < 9) {
        if (rolls[rollIndex] === 10) {
          rollIndex += 1;
        } else {
          if (rollIndex + 1 < rolls.length) {
            if (rolls[rollIndex] + rolls[rollIndex + 1] > 10) {
              return false;
            }
          }
          rollIndex += 2;
        }
      } else {
        // 10th frame
        if (rolls[rollIndex] === 10) {
          if (rollIndex + 1 < rolls.length && rolls[rollIndex + 1] !== 10) {
            if (rollIndex + 2 < rolls.length) {
              if (rolls[rollIndex + 1] + rolls[rollIndex + 2] > 10) {
                return false;
              }
            }
          }
          rollIndex += 3;
        } else {
          if (rollIndex + 1 < rolls.length) {
            if (rolls[rollIndex] + rolls[rollIndex + 1] > 10) {
              return false;
            }
          }
          rollIndex += 3;
        }
      }
    }

    return true;
  }

  isGameOver() {
    const rolls = this.rolls;
    let rollIndex = 0;

    for (let frame = 0; frame < 10; frame++) {
      if (rollIndex >= rolls.length) return false;

      if (frame < 9) {
        if (rolls[rollIndex] === 10) {
          rollIndex += 1;
        } else {
          if (rollIndex + 1 >= rolls.length) return false;
          rollIndex += 2;
        }
      } else {
        // 10th frame
        if (rolls[rollIndex] === 10) {
          if (rollIndex + 2 >= rolls.length) return false;
          rollIndex += 3;
        } else {
          if (rollIndex + 1 >= rolls.length) return false;
          if (rolls[rollIndex] + rolls[rollIndex + 1] === 10) {
            if (rollIndex + 2 >= rolls.length) return false;
            rollIndex += 3;
          } else {
            rollIndex += 2;
          }
        }
      }
    }

    return true;
  }

  score() {
    if (!this.isGameOver()) {
      throw new Error('Score cannot be taken until the end of the game');
    }

    let score = 0;
    let rollIndex = 0;

    for (let frame = 0; frame < 10; frame++) {
      if (this.rolls[rollIndex] === 10) {
        // Strike
        score += 10 + this.rolls[rollIndex + 1] + this.rolls[rollIndex + 2];
        rollIndex += 1;
      } else if (this.rolls[rollIndex] + this.rolls[rollIndex + 1] === 10) {
        // Spare
        score += 10 + this.rolls[rollIndex + 2];
        rollIndex += 2;
      } else {
        // Open frame
        score += this.rolls[rollIndex] + this.rolls[rollIndex + 1];
        rollIndex += 2;
      }
    }

    return score;
  }
}
```

> Tokens: 7.5k sent, 2.2k received.  
> Applied edit to bowling.js  
```

> test
> jest ./*

PASS ./bowling.spec.js
  Bowling
    Check game can be scored correctly.
      ✓ should be able to score a game with all zeros (3 ms)
      ✓ should be able to score a game with no strikes or spares
      ✓ a spare followed by zeros is worth ten points
      ✓ points scored in the roll after a spare are counted twice
      ✓ consecutive spares each get a one roll bonus (1 ms)
      ✓ a spare in the last frame gets a one roll bonus that is counted once
      ✓ a strike earns ten points in a frame with a single roll
      ✓ points scored in the two rolls after a strike are counted twice as a bonus
      ✓ consecutive strikes each get the two roll bonus (1 ms)
      ✓ a strike in the last frame gets a two roll bonuses that is counted once (1 ms)
      ✓ rolling a spare with the two roll bonus does not get a bonus roll (1 ms)
      ✓ strikes with the two roll bonus do not get bonus rolls
      ✓ a strike with the one roll bonus after a spare in the last frame does not get a bonus (1 ms)
      ✓ all strikes is a perfect game
    Check game rules.
      ✓ rolls cannot score negative points (2 ms)
      ✓ a roll cannot score more than 10 points
      ✓ two rolls in a frame cannot score more than 10 points
      ✓ bonus roll after a strike in the last frame cannot score more than 10 points (1 ms)
      ✓ two bonus rolls after a strike in the last frame cannot score more than 10 points (1 ms)
      ✓ two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike (1 ms)
      ✓ the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike
      ✓ second bonus roll after a strike in the last frame cannot score more than 10 points
      ✓ an unstarted game cannot be scored (1 ms)
      ✓ an incomplete game cannot be scored (1 ms)
      ✓ cannot roll if game already has ten frames
      ✓ bonus rolls for a strike in the last frame must be rolled before score can be calculated (1 ms)
      ✓ both bonus rolls for a strike in the last frame must be rolled before score can be calculated
      ✓ bonus roll for a spare in the last frame must be rolled before score can be calculated (1 ms)
      ✓ cannot roll after bonus roll for spare (1 ms)
      ✓ cannot roll after bonus rolls for strike

Test Suites: 1 passed, 1 total
Tests:       30 passed, 30 total
Snapshots:   0 total
Time:        0.517 s, estimated 1 s
Ran all test suites matching ./LICENSE|./babel.config.js|./bowling.js|./bowling.spec.js|./node_modules|./package-lock.json|./package.json.

```