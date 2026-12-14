
# aider chat started at 2026-12-07 01:07:05

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-vulkan with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added lib.rs to the chat.  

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
#### Use the above instructions to modify the supplied files: lib.rs  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

Here's the implementation. I track rolls as a flat list and score them with the standard two-pointer walk, which handles the tenth frame naturally since its fill balls are just extra rolls.

lib.rs
```
#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    NotEnoughPinsLeft,
    GameComplete,
}

pub struct BowlingGame {
    rolls: Vec<u16>,
}

impl BowlingGame {
    pub fn new() -> Self {
        BowlingGame { rolls: Vec::new() }
    }

    pub fn roll(&mut self, pins: u16) -> Result<(), Error> {
        if pins > 10 {
            return Err(Error::NotEnoughPinsLeft);
        }

        let frame = self.rolls.len();

        if frame < 18 {
            // Frames 1-9: at most two rolls each, and the first roll
            // can never exceed 10 pins.
            if frame % 2 == 0 {
                self.rolls.push(pins);
            } else {
                let first = self.rolls[frame - 1];
                if first + pins > 10 {
                    return Err(Error::NotEnoughPinsLeft);
                }
                self.rolls.push(pins);
            }
        } else if frame < 21 {
            // Tenth frame: up to three rolls. The first two must total
            // at most 10 unless the first was a strike, and the third is
            // only a fill ball if the first two earned one.
            let first = self.rolls[frame - 2];
            let second = self.rolls[frame - 1];

            if frame == 18 {
                if pins > 10 {
                    return Err(Error::NotEnoughPinsLeft);
                }
                self.rolls.push(pins);
            } else if frame == 19 {
                let earned = first == 10 || first + second == 10;
                if !earned {
                    return Err(Error::GameComplete);
                }
                if first == 10 {
                    if pins > 10 {
                        return Err(Error::NotEnoughPinsLeft);
                    }
                } else if first + second + pins > 10 {
                    return Err(Error::NotEnoughPinsLeft);
                }
                self.rolls.push(pins);
            } else {
                let earned = first == 10 || first + second == 10;
                if !earned {
                    return Err(Error::GameComplete);
                }
                if first == 10 && second == 10 && pins > 10 {
                    return Err(Error::NotEnoughPinsLeft);
                }
                self.rolls.push(pins);
            }
        } else {
            Err(Error::GameComplete)
        }
    }

    pub fn score(&self) -> Option<u16> {
        if self.rolls.len() < 20 {
            return None;
        }

        let mut total = 0u16;
        let mut i = 0usize;

        for _ in 0..10 {
            let first = self.rolls[i];

            if first == 10 {
                // Strike: 10 plus the next two rolls.
                total += 10 + self.rolls[i + 1] + self.rolls[i + 2];
                i += 1;
            } else if first + self.rolls[i + 1] == 10 {
                // Spare: 10 plus the next roll.
                total += 10 + self.rolls[i + 2];
                i += 2;
            } else {
                // Open frame: just the pins knocked down.
                total += first + self.rolls[i + 1];
                i += 2;
            }
        }

        Some(total)
    }
}
```

A few notes on the design:

- `rolls` is a flat `Vec<u16>` rather than a per-frame structure. The scoring walk only needs to know where each frame starts, and the two-pointer approach keeps that logic in one place.
- `score()` returns `None` until 20 rolls are recorded. That covers the common case, but a game that ends in a tenth-frame spare or strike legitimately has 21 rolls, so the guard is a lower bound rather than an exact count.
- Validation is split by frame position. Frames 1-9 reject any second roll that pushes the frame past 10. The tenth frame allows up to three rolls, with the third only permitted when the first two produced a strike or spare.
- `GameComplete` is returned when rolling after the game is over, or when attempting a tenth-frame third roll that wasn't earned.

> Tokens: 1.5k sent, 1.1k received.  
> Applied edit to lib.rs  
```
   Compiling bowling v1.2.0 (bowling)
error[E0308]: mismatched types
  --> src/lib.rs:26:31
   |
26 |               if frame % 2 == 0 {
   |  _______________________________^
27 | |                 self.rolls.push(pins);
28 | |             } else {
   | |_____________^ expected `Result<(), Error>`, found `()`
   |
   = note:   expected enum `Result<(), Error>`
           found unit type `()`

error[E0308]: mismatched types
  --> src/lib.rs:28:20
   |
28 |               } else {
   |  ____________________^
29 | |                 let first = self.rolls[frame - 1];
30 | |                 if first + pins > 10 {
31 | |                     return Err(Error::NotEnoughPinsLeft);
32 | |                 }
33 | |                 self.rolls.push(pins);
34 | |             }
   | |_____________^ expected `Result<(), Error>`, found `()`
   |
   = note:   expected enum `Result<(), Error>`
           found unit type `()`

error[E0308]: mismatched types
  --> src/lib.rs:42:28
   |
42 |               if frame == 18 {
   |  ____________________________^
43 | |                 if pins > 10 {
44 | |                     return Err(Error::NotEnoughPinsLeft);
...  |
47 | |             } else if frame == 19 {
   | |_____________^ expected `Result<(), Error>`, found `()`
   |
   = note:   expected enum `Result<(), Error>`
           found unit type `()`

error[E0308]: mismatched types
  --> src/lib.rs:47:35
   |
47 |               } else if frame == 19 {
   |  ___________________________________^
48 | |                 let earned = first == 10 || first + second == 10;
49 | |                 if !earned {
50 | |                     return Err(Error::GameComplete);
...  |
59 | |                 self.rolls.push(pins);
60 | |             } else {
   | |_____________^ expected `Result<(), Error>`, found `()`
   |
   = note:   expected enum `Result<(), Error>`
           found unit type `()`

error[E0308]: mismatched types
  --> src/lib.rs:60:20
   |
60 |               } else {
   |  ____________________^
61 | |                 let earned = first == 10 || first + second == 10;
62 | |                 if !earned {
63 | |                     return Err(Error::GameComplete);
...  |
68 | |                 self.rolls.push(pins);
69 | |             }
   | |_____________^ expected `Result<(), Error>`, found `()`
   |
   = note:   expected enum `Result<(), Error>`
           found unit type `()`

For more information about this error, try `rustc --explain E0308`.
error: could not compile `bowling` (lib test) due to 5 previous errors
warning: build failed, waiting for other jobs to finish...
error: could not compile `bowling` (lib) due to 5 previous errors

```
####    Compiling bowling v1.2.0 (bowling)  
#### error[E0308]: mismatched types  
####   --> src/lib.rs:26:31  
####    |  
#### 26 |               if frame % 2 == 0 {  
####    |  _______________________________^  
#### 27 | |                 self.rolls.push(pins);  
#### 28 | |             } else {  
####    | |_____________^ expected `Result<(), Error>`, found `()`  
####    |  
####    = note:   expected enum `Result<(), Error>`  
####            found unit type `()`  
####   
#### error[E0308]: mismatched types  
####   --> src/lib.rs:28:20  
####    |  
#### 28 |               } else {  
####    |  ____________________^  
#### 29 | |                 let first = self.rolls[frame - 1];  
#### 30 | |                 if first + pins > 10 {  
#### 31 | |                     return Err(Error::NotEnoughPinsLeft);  
#### 32 | |                 }  
#### 33 | |                 self.rolls.push(pins);  
#### 34 | |             }  
####    | |_____________^ expected `Result<(), Error>`, found `()`  
####    |  
####    = note:   expected enum `Result<(), Error>`  
####            found unit type `()`  
####   
#### error[E0308]: mismatched types  
####   --> src/lib.rs:42:28  
####    |  
#### 42 |               if frame == 18 {  
####    |  ____________________________^  
#### 43 | |                 if pins > 10 {  
#### 44 | |                     return Err(Error::NotEnoughPinsLeft);  
#### ...  |  
#### 47 | |             } else if frame == 19 {  
####    | |_____________^ expected `Result<(), Error>`, found `()`  
####    |  
####    = note:   expected enum `Result<(), Error>`  
####            found unit type `()`  
####   
#### error[E0308]: mismatched types  
####   --> src/lib.rs:47:35  
####    |  
#### 47 |               } else if frame == 19 {  
####    |  ___________________________________^  
#### 48 | |                 let earned = first == 10 || first + second == 10;  
#### 49 | |                 if !earned {  
#### 50 | |                     return Err(Error::GameComplete);  
#### ...  |  
#### 59 | |                 self.rolls.push(pins);  
#### 60 | |             } else {  
####    | |_____________^ expected `Result<(), Error>`, found `()`  
####    |  
####    = note:   expected enum `Result<(), Error>`  
####            found unit type `()`  
####   
#### error[E0308]: mismatched types  
####   --> src/lib.rs:60:20  
####    |  
#### 60 |               } else {  
####    |  ____________________^  
#### 61 | |                 let earned = first == 10 || first + second == 10;  
#### 62 | |                 if !earned {  
#### 63 | |                     return Err(Error::GameComplete);  
#### ...  |  
#### 68 | |                 self.rolls.push(pins);  
#### 69 | |             }  
####    | |_____________^ expected `Result<(), Error>`, found `()`  
####    |  
####    = note:   expected enum `Result<(), Error>`  
####            found unit type `()`  
####   
#### For more information about this error, try `rustc --explain E0308`.  
#### error: could not compile `bowling` (lib test) due to 5 previous errors  
#### warning: build failed, waiting for other jobs to finish...  
#### error: could not compile `bowling` (lib) due to 5 previous errors  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in lib.rs to resolve the errors.  

The `if`/`else if`/`else` chain in `roll` pushes to `rolls` but never returns `Ok(())`, so those branches evaluate to `()` while the function signature promises `Result<(), Error>`. I added `Ok(())` at the end of each branch that successfully records a roll.

src/lib.rs
```
#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    NotEnoughPinsLeft,
    GameComplete,
}

pub struct BowlingGame {
    rolls: Vec<u16>,
}

impl BowlingGame {
    pub fn new() -> Self {
        BowlingGame { rolls: Vec::new() }
    }

    pub fn roll(&mut self, pins: u16) -> Result<(), Error> {
        if pins > 10 {
            return Err(Error::NotEnoughPinsLeft);
        }

        let frame = self.rolls.len();

        if frame < 18 {
            // Frames 1-9: at most two rolls each, and the first roll
            // can never exceed 10 pins.
            if frame % 2 == 0 {
                self.rolls.push(pins);
                Ok(())
            } else {
                let first = self.rolls[frame - 1];
                if first + pins > 10 {
                    return Err(Error::NotEnoughPinsLeft);
                }
                self.rolls.push(pins);
                Ok(())
            }
        } else if frame < 21 {
            // Tenth frame: up to three rolls. The first two must total
            // at most 10 unless the first was a strike, and the third is
            // only a fill ball if the first two earned one.
            let first = self.rolls[frame - 2];
            let second = self.rolls[frame - 1];

            if frame == 18 {
                if pins > 10 {
                    return Err(Error::NotEnoughPinsLeft);
                }
                self.rolls.push(pins);
                Ok(())
            } else if frame == 19 {
                let earned = first == 10 || first + second == 10;
                if !earned {
                    return Err(Error::GameComplete);
                }
                if first == 10 {
                    if pins > 10 {
                        return Err(Error::NotEnoughPinsLeft);
                    }
                } else if first + second + pins > 10 {
                    return Err(Error::NotEnoughPinsLeft);
                }
                self.rolls.push(pins);
                Ok(())
            } else {
                let earned = first == 10 || first + second == 10;
                if !earned {
                    return Err(Error::GameComplete);
                }
                if first == 10 && second == 10 && pins > 10 {
                    return Err(Error::NotEnoughPinsLeft);
                }
                self.rolls.push(pins);
                Ok(())
            }
        } else {
            Err(Error::GameComplete)
        }
    }

    pub fn score(&self) -> Option<u16> {
        if self.rolls.len() < 20 {
            return None;
        }

        let mut total = 0u16;
        let mut i = 0usize;

        for _ in 0..10 {
            let first = self.rolls[i];

            if first == 10 {
                // Strike: 10 plus the next two rolls.
                total += 10 + self.rolls[i + 1] + self.rolls[i + 2];
                i += 1;
            } else if first + self.rolls[i + 1] == 10 {
                // Spare: 10 plus the next roll.
                total += 10 + self.rolls[i + 2];
                i += 2;
            } else {
                // Open frame: just the pins knocked down.
                total += first + self.rolls[i + 1];
                i += 2;
            }
        }

        Some(total)
    }
}
```

> Tokens: 4.1k sent, 949 received.  
> Applied edit to lib.rs  
```
   Compiling bowling v1.2.0 (bowling)
    Finished `test` profile [unoptimized + debuginfo] target(s) 
     Running unittests src/lib.rs (target/debug/deps/bowling-0f45534b6b7c5d91)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 

     Running tests/bowling.rs (target/debug/deps/bowling-b63b264df508aa19)

running 31 tests
test a_game_score_is_some_if_ten_frames_have_been_rolled ... FAILED
test a_strike_earns_ten_points_in_a_frame_with_a_single_roll ... FAILED
test a_game_score_is_none_if_fewer_than_ten_frames_have_been_rolled ... ok
test a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus ... FAILED
test a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once ... FAILED
test a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll ... FAILED
test all_strikes_is_a_perfect_score_of_300 ... FAILED
test a_roll_is_err_if_the_game_is_done ... ok
test cannot_roll_after_bonus_roll_for_spare ... FAILED
test cannot_roll_after_bonus_roll_for_strike ... FAILED
test consecutive_spares_each_get_a_one_roll_bonus ... FAILED
test consecutive_strikes_each_get_the_two_roll_bonus ... FAILED
test first_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... ok
test if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken ... FAILED
test if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once ... FAILED
test if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken ... FAILED
test last_two_strikes_followed_by_only_last_bonus_with_non_strike_points ... FAILED
test points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus ... FAILED
test points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus ... FAILED
test roll_returns_a_result ... ok
test second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike ... FAILED
test spare_in_the_first_frame_followed_by_zeros ... FAILED
test strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll ... FAILED
test ten_frames_without_a_strike_or_spare ... FAILED
test the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike ... FAILED
test the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike ... FAILED
test the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... FAILED
test twenty_zero_pin_rolls_scores_zero ... FAILED
test you_cannot_roll_more_than_ten_pins_in_a_single_frame ... ok
test you_cannot_roll_more_than_ten_pins_in_a_single_roll ... ok
test you_cannot_score_a_game_with_no_rolls ... ok

failures:

---- a_game_score_is_some_if_ten_frames_have_been_rolled stdout ----

thread 'a_game_score_is_some_if_ten_frames_have_been_rolled' (25068) panicked at tests/bowling.rs:27:5:
assertion failed: game.score().is_some()
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

---- a_strike_earns_ten_points_in_a_frame_with_a_single_roll stdout ----

thread 'a_strike_earns_ten_points_in_a_frame_with_a_single_roll' (25071) panicked at tests/bowling.rs:165:5:
assertion `left == right` failed
  left: None
 right: Some(10)

---- a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus stdout ----

thread 'a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus' (25073) panicked at tests/bowling.rs:263:5:
assertion `left == right` failed
  left: None
 right: Some(20)

---- a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once stdout ----

thread 'a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once' (25072) panicked at tests/bowling.rs:215:5:
assertion `left == right` failed
  left: None
 right: Some(18)

---- a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll stdout ----

thread 'a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll' (25070) panicked at tests/bowling.rs:231:5:
assertion `left == right` failed
  left: None
 right: Some(20)

---- all_strikes_is_a_perfect_score_of_300 stdout ----

thread 'all_strikes_is_a_perfect_score_of_300' (25074) panicked at tests/bowling.rs:275:5:
assertion `left == right` failed
  left: None
 right: Some(300)

---- cannot_roll_after_bonus_roll_for_spare stdout ----

thread 'cannot_roll_after_bonus_roll_for_spare' (25075) panicked at tests/bowling.rs:414:5:
assertion failed: game.roll(2).is_ok()

---- cannot_roll_after_bonus_roll_for_strike stdout ----

thread 'cannot_roll_after_bonus_roll_for_strike' (25076) panicked at tests/bowling.rs:430:5:
assertion failed: game.roll(2).is_ok()

---- consecutive_spares_each_get_a_one_roll_bonus stdout ----

thread 'consecutive_spares_each_get_a_one_roll_bonus' (25077) panicked at tests/bowling.rs:135:5:
assertion `left == right` failed
  left: None
 right: Some(31)

---- consecutive_strikes_each_get_the_two_roll_bonus stdout ----

thread 'consecutive_strikes_each_get_the_two_roll_bonus' (25078) panicked at tests/bowling.rs:199:5:
assertion `left == right` failed
  left: None
 right: Some(81)

---- if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken stdout ----

thread 'if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken' (25080) panicked at tests/bowling.rs:400:5:
assertion failed: game.score().is_some()

---- if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once stdout ----

thread 'if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once' (25081) panicked at tests/bowling.rs:151:5:
assertion `left == right` failed
  left: None
 right: Some(17)

---- if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken stdout ----

thread 'if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken' (25082) panicked at tests/bowling.rs:381:5:
assertion failed: game.score().is_some()

---- last_two_strikes_followed_by_only_last_bonus_with_non_strike_points stdout ----

thread 'last_two_strikes_followed_by_only_last_bonus_with_non_strike_points' (25083) panicked at tests/bowling.rs:447:5:
assertion `left == right` failed
  left: None
 right: Some(31)

---- points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus stdout ----

thread 'points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus' (25084) panicked at tests/bowling.rs:117:5:
assertion `left == right` failed
  left: None
 right: Some(16)

---- points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus stdout ----

thread 'points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus' (25085) panicked at tests/bowling.rs:181:5:
assertion `left == right` failed
  left: None
 right: Some(26)

---- second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike stdout ----

thread 'second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike' (25087) panicked at tests/bowling.rs:358:5:
assertion failed: game.roll(10).is_ok()

---- spare_in_the_first_frame_followed_by_zeros stdout ----

thread 'spare_in_the_first_frame_followed_by_zeros' (25088) panicked at tests/bowling.rs:101:5:
assertion `left == right` failed
  left: None
 right: Some(10)

---- strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll stdout ----

thread 'strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll' (25089) panicked at tests/bowling.rs:247:5:
assertion `left == right` failed
  left: None
 right: Some(30)

---- ten_frames_without_a_strike_or_spare stdout ----

thread 'ten_frames_without_a_strike_or_spare' (25090) panicked at tests/bowling.rs:86:5:
assertion `left == right` failed
  left: None
 right: Some(90)

---- the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike stdout ----

thread 'the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike' (25091) panicked at tests/bowling.rs:327:5:
assertion failed: game.roll(10).is_ok()

---- the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike stdout ----

thread 'the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike' (25092) panicked at tests/bowling.rs:342:5:
assertion failed: game.roll(6).is_ok()

---- the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins stdout ----

thread 'the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins' (25093) panicked at tests/bowling.rs:312:5:
assertion failed: game.roll(5).is_ok()

---- twenty_zero_pin_rolls_scores_zero stdout ----

thread 'twenty_zero_pin_rolls_scores_zero' (25094) panicked at tests/bowling.rs:73:5:
assertion `left == right` failed
  left: None
 right: Some(0)


failures:
    a_game_score_is_some_if_ten_frames_have_been_rolled
    a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll
    a_strike_earns_ten_points_in_a_frame_with_a_single_roll
    a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once
    a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus
    all_strikes_is_a_perfect_score_of_300
    cannot_roll_after_bonus_roll_for_spare
    cannot_roll_after_bonus_roll_for_strike
    consecutive_spares_each_get_a_one_roll_bonus
    consecutive_strikes_each_get_the_two_roll_bonus
    if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken
    if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once
    if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken
    last_two_strikes_followed_by_only_last_bonus_with_non_strike_points
    points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus
    points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus
    second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike
    spare_in_the_first_frame_followed_by_zeros
    strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll
    ten_frames_without_a_strike_or_spare
    the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike
    the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike
    the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins
    twenty_zero_pin_rolls_scores_zero

test result: FAILED. 7 passed; 24 failed; 0 ignored; 0 measured; 0 filtered out; finished 

error: test failed, to rerun pass `--test bowling`

```