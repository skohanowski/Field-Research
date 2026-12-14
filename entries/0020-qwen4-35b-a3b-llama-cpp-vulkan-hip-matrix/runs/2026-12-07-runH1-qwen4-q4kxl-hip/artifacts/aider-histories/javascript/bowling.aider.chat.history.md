
# aider chat started at 2026-12-07 02:01:25

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-hip with whole edit format  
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

I'll implement the bowling game scoring logic. The key points are:

1. Track rolls in a flat array
2. Score frames 1-9 with strike/spare bonuses
3. The 10th frame is just the raw sum of its rolls (no bonuses)

bowling.js
```
//
// Scoring for a game of ten-pin bowling.
//

export class Bowling {
  constructor() {
    this._rolls = [];
  }

  roll(pins) {
    this._rolls.push(pins);
  }

  score() {
    let rolls = this._rolls;
    let index = 0;
    let total = 0;

    for (let frame = 0; frame < 10; frame++) {
      if (rolls[index] === 10) {
        // Strike: 10 plus the next two rolls.
        total += 10 + (rolls[index + 1] || 0) + (rolls[index + 2] || 0);
        index += 1;
      } else if ((rolls[index] || 0) + (rolls[index + 1] || 0) === 10) {
        // Spare: 10 plus the next roll.
        total += 10 + (rolls[index + 2] || 0);
        index += 2;
      } else {
        // Open frame: just the pins knocked down.
        total += (rolls[index] || 0) + (rolls[index + 1] || 0);
        index += 2;
      }
    }

    return total;
  }
}
```

**How it works:**

- `roll(pins)` simply appends the number of pins to a flat list of rolls.
- `score()` walks through the rolls frame by frame:
  - **Strike** (`rolls[index] === 10`): advances one roll, adds `10 + next two rolls`.
  - **Spare** (two rolls summing to 10): advances two rolls, adds `10 + next roll`.
  - **Open frame**: advances two rolls, adds the two roll values.
- The 10th frame naturally works because its rolls are simply summed — a strike there adds `10 + fill1 + fill2`, a spare adds `10 + fill`, and an open frame adds both rolls, which matches the rules exactly.

> Tokens: 1.4k sent, 539 received.  
> Applied edit to bowling.js  
```

> test
> jest ./*

FAIL ./bowling.spec.js
  Bowling
    Check game can be scored correctly.
      ✓ should be able to score a game with all zeros (3 ms)
      ✓ should be able to score a game with no strikes or spares
      ✓ a spare followed by zeros is worth ten points (1 ms)
      ✓ points scored in the roll after a spare are counted twice (3 ms)
      ✓ consecutive spares each get a one roll bonus
      ✓ a spare in the last frame gets a one roll bonus that is counted once
      ✓ a strike earns ten points in a frame with a single roll
      ✓ points scored in the two rolls after a strike are counted twice as a bonus (1 ms)
      ✓ consecutive strikes each get the two roll bonus (1 ms)
      ✓ a strike in the last frame gets a two roll bonuses that is counted once
      ✓ rolling a spare with the two roll bonus does not get a bonus roll
      ✓ strikes with the two roll bonus do not get bonus rolls (1 ms)
      ✓ a strike with the one roll bonus after a spare in the last frame does not get a bonus
      ✓ all strikes is a perfect game
    Check game rules.
      ✕ rolls cannot score negative points (1 ms)
      ✕ a roll cannot score more than 10 points
      ✕ two rolls in a frame cannot score more than 10 points
      ✕ bonus roll after a strike in the last frame cannot score more than 10 points
      ✕ two bonus rolls after a strike in the last frame cannot score more than 10 points (1 ms)
      ✓ two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike (1 ms)
      ✕ the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike
      ✕ second bonus roll after a strike in the last frame cannot score more than 10 points
      ✕ an unstarted game cannot be scored
      ✕ an incomplete game cannot be scored (1 ms)
      ✕ cannot roll if game already has ten frames
      ✕ bonus rolls for a strike in the last frame must be rolled before score can be calculated
      ✕ both bonus rolls for a strike in the last frame must be rolled before score can be calculated (1 ms)
      ✕ bonus roll for a spare in the last frame must be rolled before score can be calculated
      ✕ cannot roll after bonus roll for spare (1 ms)
      ✕ cannot roll after bonus rolls for strike

  ● Bowling › Check game rules. › rolls cannot score negative points

    expect(received).toThrow(expected)

    Expected message: "Negative roll is invalid"

    Received function did not throw

      155 |       expect(() => {
      156 |         bowling.roll(-1);
    > 157 |       }).toThrow(new Error('Negative roll is invalid'));
          |          ^
      158 |     });
      159 |
      160 |     test('a roll cannot score more than 10 points', () => {

      at Object.toThrow (bowling.spec.js:157:10)

  ● Bowling › Check game rules. › a roll cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"

    Received function did not throw

      162 |       expect(() => {
      163 |         bowling.roll(11);
    > 164 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));
          |          ^
      165 |     });
      166 |
      167 |     test('two rolls in a frame cannot score more than 10 points', () => {

      at Object.toThrow (bowling.spec.js:164:10)

  ● Bowling › Check game rules. › two rolls in a frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"

    Received function did not throw

      170 |       expect(() => {
      171 |         bowling.roll(6);
    > 172 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));
          |          ^
      173 |     });
      174 |
      175 |     test('bonus roll after a strike in the last frame cannot score more than 10 points', () => {

      at Object.toThrow (bowling.spec.js:172:10)

  ● Bowling › Check game rules. › bonus roll after a strike in the last frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"

    Received function did not throw

      181 |       expect(() => {
      182 |         bowling.roll(11);
    > 183 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));
          |          ^
      184 |     });
      185 |
      186 |     test('two bonus rolls after a strike in the last frame cannot score more than 10 points', () => {

      at Object.toThrow (bowling.spec.js:183:10)

  ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"

    Received function did not throw

      194 |       expect(() => {
      195 |         bowling.roll(6);
    > 196 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));
          |          ^
      197 |     });
      198 |
      199 |     test('two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike', () => {

      at Object.toThrow (bowling.spec.js:196:10)

  ● Bowling › Check game rules. › the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"

    Received function did not throw

      218 |       expect(() => {
      219 |         bowling.roll(10);
    > 220 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));
          |          ^
      221 |     });
      222 |
      223 |     test('second bonus roll after a strike in the last frame cannot score more than 10 points', () => {

      at Object.toThrow (bowling.spec.js:220:10)

  ● Bowling › Check game rules. › second bonus roll after a strike in the last frame cannot score more than 10 points

    expect(received).toThrow(expected)

    Expected message: "Pin count exceeds pins on the lane"

    Received function did not throw

      231 |       expect(() => {
      232 |         bowling.roll(11);
    > 233 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));
          |          ^
      234 |     });
      235 |
      236 |     test('an unstarted game cannot be scored', () => {

      at Object.toThrow (bowling.spec.js:233:10)

  ● Bowling › Check game rules. › an unstarted game cannot be scored

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"

    Received function did not throw

      238 |       expect(() => {
      239 |         bowling.score();
    > 240 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));
          |          ^
      241 |     });
      242 |
      243 |     test('an incomplete game cannot be scored', () => {

      at Object.toThrow (bowling.spec.js:240:10)

  ● Bowling › Check game rules. › an incomplete game cannot be scored

    expect(received).toThrow(expected)

    Expected message: "Score cannot be taken until the end of the game"

    Received function did not throw

      249 |       expect(() => {
      250 |         bowling.score();
    > 251 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));
          |          ^
      252 |     });
      253 |
      254 |     test('cannot roll if game already has ten frames', () => {

      at Object.toThrow (bowling.spec.js:251:10)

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

    expect(received).toThrow(expected)

    Expected message: "Cannot roll after game is over"

    Received function did not throw

      325 |       expect(() => {
      326 |         bowling.roll(2);
    > 327 |       }).toThrow(new Error('Cannot roll after game is over'));
          |          ^
      328 |     });
      329 |   });
      330 | });

      at Object.toThrow (bowling.spec.js:327:10)

Test Suites: 1 failed, 1 total
Tests:       15 failed, 15 passed, 30 total
Snapshots:   0 total
Time:        0.593 s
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
####       ✓ a spare followed by zeros is worth ten points (1 ms)  
####       ✓ points scored in the roll after a spare are counted twice (3 ms)  
####       ✓ consecutive spares each get a one roll bonus  
####       ✓ a spare in the last frame gets a one roll bonus that is counted once  
####       ✓ a strike earns ten points in a frame with a single roll  
####       ✓ points scored in the two rolls after a strike are counted twice as a bonus (1 ms)  
####       ✓ consecutive strikes each get the two roll bonus (1 ms)  
####       ✓ a strike in the last frame gets a two roll bonuses that is counted once  
####       ✓ rolling a spare with the two roll bonus does not get a bonus roll  
####       ✓ strikes with the two roll bonus do not get bonus rolls (1 ms)  
####       ✓ a strike with the one roll bonus after a spare in the last frame does not get a bonus  
####       ✓ all strikes is a perfect game  
####     Check game rules.  
####       ✕ rolls cannot score negative points (1 ms)  
####       ✕ a roll cannot score more than 10 points  
####       ✕ two rolls in a frame cannot score more than 10 points  
####       ✕ bonus roll after a strike in the last frame cannot score more than 10 points  
####       ✕ two bonus rolls after a strike in the last frame cannot score more than 10 points (1 ms)  
####       ✓ two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike (1 ms)  
####       ✕ the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike  
####       ✕ second bonus roll after a strike in the last frame cannot score more than 10 points  
####       ✕ an unstarted game cannot be scored  
####       ✕ an incomplete game cannot be scored (1 ms)  
####       ✕ cannot roll if game already has ten frames  
####       ✕ bonus rolls for a strike in the last frame must be rolled before score can be calculated  
####       ✕ both bonus rolls for a strike in the last frame must be rolled before score can be calculated (1 ms)  
####       ✕ bonus roll for a spare in the last frame must be rolled before score can be calculated  
####       ✕ cannot roll after bonus roll for spare (1 ms)  
####       ✕ cannot roll after bonus rolls for strike  
####   
####   ● Bowling › Check game rules. › rolls cannot score negative points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Negative roll is invalid"  
####   
####     Received function did not throw  
####   
####       155 |       expect(() => {  
####       156 |         bowling.roll(-1);  
####     > 157 |       }).toThrow(new Error('Negative roll is invalid'));  
####           |          ^  
####       158 |     });  
####       159 |  
####       160 |     test('a roll cannot score more than 10 points', () => {  
####   
####       at Object.toThrow (bowling.spec.js:157:10)  
####   
####   ● Bowling › Check game rules. › a roll cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####   
####     Received function did not throw  
####   
####       162 |       expect(() => {  
####       163 |         bowling.roll(11);  
####     > 164 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));  
####           |          ^  
####       165 |     });  
####       166 |  
####       167 |     test('two rolls in a frame cannot score more than 10 points', () => {  
####   
####       at Object.toThrow (bowling.spec.js:164:10)  
####   
####   ● Bowling › Check game rules. › two rolls in a frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####   
####     Received function did not throw  
####   
####       170 |       expect(() => {  
####       171 |         bowling.roll(6);  
####     > 172 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));  
####           |          ^  
####       173 |     });  
####       174 |  
####       175 |     test('bonus roll after a strike in the last frame cannot score more than 10 points', () => {  
####   
####       at Object.toThrow (bowling.spec.js:172:10)  
####   
####   ● Bowling › Check game rules. › bonus roll after a strike in the last frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####   
####     Received function did not throw  
####   
####       181 |       expect(() => {  
####       182 |         bowling.roll(11);  
####     > 183 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));  
####           |          ^  
####       184 |     });  
####       185 |  
####       186 |     test('two bonus rolls after a strike in the last frame cannot score more than 10 points', () => {  
####   
####       at Object.toThrow (bowling.spec.js:183:10)  
####   
####   ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####   
####     Received function did not throw  
####   
####       194 |       expect(() => {  
####       195 |         bowling.roll(6);  
####     > 196 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));  
####           |          ^  
####       197 |     });  
####       198 |  
####       199 |     test('two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike', () => {  
####   
####       at Object.toThrow (bowling.spec.js:196:10)  
####   
####   ● Bowling › Check game rules. › the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####   
####     Received function did not throw  
####   
####       218 |       expect(() => {  
####       219 |         bowling.roll(10);  
####     > 220 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));  
####           |          ^  
####       221 |     });  
####       222 |  
####       223 |     test('second bonus roll after a strike in the last frame cannot score more than 10 points', () => {  
####   
####       at Object.toThrow (bowling.spec.js:220:10)  
####   
####   ● Bowling › Check game rules. › second bonus roll after a strike in the last frame cannot score more than 10 points  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Pin count exceeds pins on the lane"  
####   
####     Received function did not throw  
####   
####       231 |       expect(() => {  
####       232 |         bowling.roll(11);  
####     > 233 |       }).toThrow(new Error('Pin count exceeds pins on the lane'));  
####           |          ^  
####       234 |     });  
####       235 |  
####       236 |     test('an unstarted game cannot be scored', () => {  
####   
####       at Object.toThrow (bowling.spec.js:233:10)  
####   
####   ● Bowling › Check game rules. › an unstarted game cannot be scored  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####   
####     Received function did not throw  
####   
####       238 |       expect(() => {  
####       239 |         bowling.score();  
####     > 240 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));  
####           |          ^  
####       241 |     });  
####       242 |  
####       243 |     test('an incomplete game cannot be scored', () => {  
####   
####       at Object.toThrow (bowling.spec.js:240:10)  
####   
####   ● Bowling › Check game rules. › an incomplete game cannot be scored  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Score cannot be taken until the end of the game"  
####   
####     Received function did not throw  
####   
####       249 |       expect(() => {  
####       250 |         bowling.score();  
####     > 251 |       }).toThrow(new Error('Score cannot be taken until the end of the game'));  
####           |          ^  
####       252 |     });  
####       253 |  
####       254 |     test('cannot roll if game already has ten frames', () => {  
####   
####       at Object.toThrow (bowling.spec.js:251:10)  
####   
####   ● Bowling › Check game rules. › cannot roll if game already has ten frames  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Cannot roll after game is over"  
####   
####     Received function did not throw  
####   
####       262 |       expect(() => {  
####       263 |         bowling.roll(0);  
####     > 264 |       }).toThrow(new Error('Cannot roll after game is over'));  
####           |          ^  
####       265 |     });  
####       266 |  
####       267 |     test('bonus rolls for a strike in the last frame must be rolled before score can be calculated', () => {  
####   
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
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Cannot roll after game is over"  
####   
####     Received function did not throw  
####   
####       312 |       expect(() => {  
####       313 |         bowling.roll(2);  
####     > 314 |       }).toThrow(new Error('Cannot roll after game is over'));  
####           |          ^  
####       315 |     });  
####       316 |  
####       317 |     test('cannot roll after bonus rolls for strike', () => {  
####   
####       at Object.toThrow (bowling.spec.js:314:10)  
####   
####   ● Bowling › Check game rules. › cannot roll after bonus rolls for strike  
####   
####     expect(received).toThrow(expected)  
####   
####     Expected message: "Cannot roll after game is over"  
####   
####     Received function did not throw  
####   
####       325 |       expect(() => {  
####       326 |         bowling.roll(2);  
####     > 327 |       }).toThrow(new Error('Cannot roll after game is over'));  
####           |          ^  
####       328 |     });  
####       329 |   });  
####       330 | });  
####   
####       at Object.toThrow (bowling.spec.js:327:10)  
####   
#### Test Suites: 1 failed, 1 total  
#### Tests:       15 failed, 15 passed, 30 total  
#### Snapshots:   0 total  
#### Time:        0.593 s  
#### Ran all test suites matching ./LICENSE|./babel.config.js|./bowling.js|./bowling.spec.js|./node_modules|./package-lock.json|./package.json.  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in bowling.js to resolve the errors.  

The failing tests are all in the "Check game rules" section — the implementation needs input validation and game-state tracking. Here's the updated file:

bowling.js
```
//
// Scoring for a game of ten-pin bowling.
//

export class Bowling {
  constructor() {
    this._rolls = [];
  }

  /**
   * Record a single roll.
   * @param {number} pins - pins knocked down on this roll
   */
  roll(pins) {
    if (this._isGameOver()) {
      throw new Error('Cannot roll after game is over');
    }

    if (pins < 0) {
      throw new Error('Negative roll is invalid');
    }

    if (pins > 10) {
      throw new Error('Pin count exceeds pins on the lane');
    }

    const rolls = this._rolls;
    const len = rolls.length;

    // Frames 1-9: two rolls each, and the pair may not exceed 10 pins
    // unless the first roll was a strike.
    if (len < 18) {
      const frame = Math.floor(len / 2);
      const rollInFrame = len % 2;

      if (rollInFrame === 1) {
        if (rolls[len - 1] === 10) {
          throw new Error('Pin count exceeds pins on the lane');
        }
        if (rolls[len - 1] + pins > 10) {
          throw new Error('Pin count exceeds pins on the lane');
        }
      }
    }

    // Tenth frame: rolls 19 and 20 are bonus rolls.
    if (len === 19) {
      // After a strike the lane is reset, so a strike is allowed here.
      if (rolls[18] !== 10 && rolls[18] + pins > 10) {
        throw new Error('Pin count exceeds pins on the lane');
      }
    }

    if (len === 20) {
      // The second bonus roll is only allowed if the first one cleared the lane.
      if (rolls[18] !== 10 && rolls[19] !== 10 && rolls[18] + rolls[19] < 10) {
        throw new Error('Pin count exceeds pins on the lane');
      }
      if (rolls[18] === 10 && rolls[19] !== 10 && pins > 10 - rolls[19]) {
        throw new Error('Pin count exceeds pins on the lane');
      }
    }

    rolls.push(pins);
  }

  /**
   * Total score for the completed game.
   * @returns {number}
   */
  score() {
    if (!this._isGameOver()) {
      throw new Error('Score cannot be taken until the end of the game');
    }

    const rolls = this._rolls;
    let index = 0;
    let total = 0;

    for (let frame = 0; frame < 10; frame++) {
      if (rolls[index] === 10) {
        // Strike: 10 plus the next two rolls.
        total += 10 + rolls[index + 1] + rolls[index + 2];
        index += 1;
      } else if (rolls[index] + rolls[index + 1] === 10) {
        // Spare: 10 plus the next roll.
        total += 10 + rolls[index + 2];
        index += 2;
      } else {
        // Open frame: just the pins knocked down.
        total += rolls[index] + rolls[index + 1];
        index += 2;
      }
    }

    return total;
  }

  /**
   * A game is over once the tenth frame is complete:
   *  - 20 rolls always, or
   *  - 18 rolls if the tenth frame was opened (no strike, no spare), or
   *  - 19 rolls if the tenth frame started with a strike and the first
   *    bonus roll did not clear the lane.
   */
  _isGameOver() {
    const rolls = this._rolls;
    const len = rolls.length;

    if (len < 18) {
      return false;
    }

    if (len === 18) {
      return rolls[16] + rolls[17] < 10;
    }

    if (len === 19) {
      return rolls[18] !== 10;
    }

    return len >= 20;
  }
}
```

**What changed:**

1. **`roll()` validation**
   - Throws `Cannot roll after game is over` if the game is already finished.
   - Throws `Negative roll is invalid` for `pins < 0`.
   - Throws `Pin count exceeds pins on the lane` for `pins > 10`, for a second roll in frames 1–9 that exceeds 10 (or follows a strike), and for illegal tenth-frame bonus rolls (e.g. `10, 5, 5` or `10, 5, 10`).

2. **`_isGameOver()`** — determines completion from the roll count and the tenth-frame rolls: 20 rolls always ends the game, 18 rolls ends it if the tenth frame was opened, and 19 rolls ends it if the first bonus roll didn't clear the lane.

3. **`score()`** — now throws `Score cannot be taken until the end of the game` when the game isn't complete, and can index the rolls directly (no more `|| 0` fallbacks) since completeness is guaranteed.

> Tokens: 5.4k sent, 1.3k received.  
> Applied edit to bowling.js  
```

> test
> jest ./*

FAIL ./bowling.spec.js
  Bowling
    Check game can be scored correctly.
      ✕ should be able to score a game with all zeros (2 ms)
      ✕ should be able to score a game with no strikes or spares (1 ms)
      ✕ a spare followed by zeros is worth ten points (1 ms)
      ✕ points scored in the roll after a spare are counted twice (1 ms)
      ✕ consecutive spares each get a one roll bonus (1 ms)
      ✕ a spare in the last frame gets a one roll bonus that is counted once (1 ms)
      ✕ a strike earns ten points in a frame with a single roll (1 ms)
      ✕ points scored in the two rolls after a strike are counted twice as a bonus
      ✕ consecutive strikes each get the two roll bonus
      ✕ a strike in the last frame gets a two roll bonuses that is counted once
      ✕ rolling a spare with the two roll bonus does not get a bonus roll
      ✕ strikes with the two roll bonus do not get bonus rolls
      ✕ a strike with the one roll bonus after a spare in the last frame does not get a bonus
      ✕ all strikes is a perfect game (1 ms)
    Check game rules.
      ✓ rolls cannot score negative points (2 ms)
      ✓ a roll cannot score more than 10 points
      ✓ two rolls in a frame cannot score more than 10 points (1 ms)
      ✕ bonus roll after a strike in the last frame cannot score more than 10 points
      ✕ two bonus rolls after a strike in the last frame cannot score more than 10 points
      ✕ two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike
      ✕ the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike
      ✕ second bonus roll after a strike in the last frame cannot score more than 10 points (1 ms)
      ✓ an unstarted game cannot be scored (1 ms)
      ✓ an incomplete game cannot be scored
      ✕ cannot roll if game already has ten frames (1 ms)
      ✕ bonus rolls for a strike in the last frame must be rolled before score can be calculated (1 ms)
      ✕ both bonus rolls for a strike in the last frame must be rolled before score can be calculated
      ✕ bonus roll for a spare in the last frame must be rolled before score can be calculated
      ✕ cannot roll after bonus roll for spare
      ✕ cannot roll after bonus rolls for strike

  ● Bowling › Check game can be scored correctly. › should be able to score a game with all zeros

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:11:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:10:13)

  ● Bowling › Check game can be scored correctly. › should be able to score a game with no strikes or spares

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:22:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:21:13)

  ● Bowling › Check game can be scored correctly. › a spare followed by zeros is worth ten points

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:33:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:32:13)

  ● Bowling › Check game can be scored correctly. › points scored in the roll after a spare are counted twice

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:44:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:43:13)

  ● Bowling › Check game can be scored correctly. › consecutive spares each get a one roll bonus

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:55:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:54:13)

  ● Bowling › Check game can be scored correctly. › a spare in the last frame gets a one roll bonus that is counted once

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:66:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:65:13)

  ● Bowling › Check game can be scored correctly. › a strike earns ten points in a frame with a single roll

    Pin count exceeds pins on the lane

      36 |       if (rollInFrame === 1) {
      37 |         if (rolls[len - 1] === 10) {
    > 38 |           throw new Error('Pin count exceeds pins on the lane');
         |                 ^
      39 |         }
      40 |         if (rolls[len - 1] + pins > 10) {
      41 |           throw new Error('Pin count exceeds pins on the lane');

      at Bowling.roll (bowling.js:38:17)
      at roll (bowling.spec.js:75:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:74:13)

  ● Bowling › Check game can be scored correctly. › points scored in the two rolls after a strike are counted twice as a bonus

    Pin count exceeds pins on the lane

      36 |       if (rollInFrame === 1) {
      37 |         if (rolls[len - 1] === 10) {
    > 38 |           throw new Error('Pin count exceeds pins on the lane');
         |                 ^
      39 |         }
      40 |         if (rolls[len - 1] + pins > 10) {
      41 |           throw new Error('Pin count exceeds pins on the lane');

      at Bowling.roll (bowling.js:38:17)
      at roll (bowling.spec.js:84:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:83:13)

  ● Bowling › Check game can be scored correctly. › consecutive strikes each get the two roll bonus

    Pin count exceeds pins on the lane

      36 |       if (rollInFrame === 1) {
      37 |         if (rolls[len - 1] === 10) {
    > 38 |           throw new Error('Pin count exceeds pins on the lane');
         |                 ^
      39 |         }
      40 |         if (rolls[len - 1] + pins > 10) {
      41 |           throw new Error('Pin count exceeds pins on the lane');

      at Bowling.roll (bowling.js:38:17)
      at roll (bowling.spec.js:93:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:92:13)

  ● Bowling › Check game can be scored correctly. › a strike in the last frame gets a two roll bonuses that is counted once

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:104:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:103:13)

  ● Bowling › Check game can be scored correctly. › rolling a spare with the two roll bonus does not get a bonus roll

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:115:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:114:13)

  ● Bowling › Check game can be scored correctly. › strikes with the two roll bonus do not get bonus rolls

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:126:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:125:13)

  ● Bowling › Check game can be scored correctly. › a strike with the one roll bonus after a spare in the last frame does not get a bonus

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:137:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:136:13)

  ● Bowling › Check game can be scored correctly. › all strikes is a perfect game

    Pin count exceeds pins on the lane

      36 |       if (rollInFrame === 1) {
      37 |         if (rolls[len - 1] === 10) {
    > 38 |           throw new Error('Pin count exceeds pins on the lane');
         |                 ^
      39 |         }
      40 |         if (rolls[len - 1] + pins > 10) {
      41 |           throw new Error('Pin count exceeds pins on the lane');

      at Bowling.roll (bowling.js:38:17)
      at roll (bowling.spec.js:146:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:145:13)

  ● Bowling › Check game rules. › bonus roll after a strike in the last frame cannot score more than 10 points

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:179:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:178:13)

  ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame cannot score more than 10 points

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:192:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:191:13)

  ● Bowling › Check game rules. › two bonus rolls after a strike in the last frame can score more than 10 points if one is a strike

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:205:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:204:13)

  ● Bowling › Check game rules. › the second bonus rolls after a strike in the last frame cannot be a strike if the first one is not a strike

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:216:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:215:13)

  ● Bowling › Check game rules. › second bonus roll after a strike in the last frame cannot score more than 10 points

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:229:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:228:13)

  ● Bowling › Check game rules. › cannot roll if game already has ten frames

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:260:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:259:13)

  ● Bowling › Check game rules. › bonus rolls for a strike in the last frame must be rolled before score can be calculated

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:271:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:270:13)

  ● Bowling › Check game rules. › both bonus rolls for a strike in the last frame must be rolled before score can be calculated

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:284:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:283:13)

  ● Bowling › Check game rules. › bonus roll for a spare in the last frame must be rolled before score can be calculated

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:297:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:296:13)

  ● Bowling › Check game rules. › cannot roll after bonus roll for spare

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:310:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:309:13)

  ● Bowling › Check game rules. › cannot roll after bonus rolls for strike

    Cannot roll after game is over

      14 |   roll(pins) {
      15 |     if (this._isGameOver()) {
    > 16 |       throw new Error('Cannot roll after game is over');
         |             ^
      17 |     }
      18 |
      19 |     if (pins < 0) {

      at Bowling.roll (bowling.js:16:13)
      at roll (bowling.spec.js:323:17)
          at Array.forEach (<anonymous>)
      at Object.forEach (bowling.spec.js:322:13)

Test Suites: 1 failed, 1 total
Tests:       25 failed, 5 passed, 30 total
Snapshots:   0 total
Time:        0.57 s, estimated 1 s
Ran all test suites matching ./LICENSE|./babel.config.js|./bowling.js|./bowling.spec.js|./node_modules|./package-lock.json|./package.json.

```