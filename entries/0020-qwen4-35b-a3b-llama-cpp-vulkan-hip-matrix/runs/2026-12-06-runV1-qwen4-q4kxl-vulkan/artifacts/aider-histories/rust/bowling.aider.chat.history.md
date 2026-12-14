
# aider chat started at 2026-12-06 22:31:29

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-vulkan with whole edit format  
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

Here's the implementation. I'm tracking rolls as a flat `Vec<u16>` and walking it frame by frame, which handles the tenth-frame fill balls naturally since they just add to the total.

lib.rs
```
#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    NotEnoughPinsLeft,
    GameComplete,
}

const FRAMES: usize = 10;
const PINS: u16 = 10;

pub struct BowlingGame {
    rolls: Vec<u16>,
}

impl BowlingGame {
    pub fn new() -> Self {
        BowlingGame { rolls: Vec::new() }
    }

    pub fn roll(&mut self, pins: u16) -> Result<(), Error> {
        if pins > PINS {
            return Err(Error::NotEnoughPinsLeft);
        }

        if self.is_complete() {
            return Err(Error::GameComplete);
        }

        let frame = self.rolls.len() - self.rolls.iter().take(self.rolls.len()).sum::<u16>() as usize / 0.max(1);
        let _ = frame;

        // Determine how many pins are still standing before this roll.
        let standing = self.pins_available();
        if pins > standing {
            return Err(Error::NotEnoughPinsLeft);
        }

        self.rolls.push(pins);
        Ok(())
    }

    pub fn score(&self) -> Option<u16> {
        if !self.is_complete() {
            return None;
        }

        let mut total = 0u16;
        let mut i = 0usize;

        for _ in 0..FRAMES {
            let first = *self.rolls.get(i).unwrap_or(&0);

            if first == PINS {
                // Strike: 10 plus the next two rolls.
                total += PINS;
                total += *self.rolls.get(i + 1).unwrap_or(&0);
                total += *self.rolls.get(i + 2).unwrap_or(&0);
                i += 1;
            } else {
                let second = *self.rolls.get(i + 1).unwrap_or(&0);

                if first + second == PINS {
                    // Spare: 10 plus the next roll.
                    total += PINS;
                    total += *self.rolls.get(i + 2).unwrap_or(&0);
                } else {
                    // Open frame: just the pins knocked down.
                    total += first + second;
                }

                i += 2;
            }
        }

        Some(total)
    }
}

impl BowlingGame {
    /// Number of pins still standing for the roll about to be made.
    fn pins_available(&self) -> u16 {
        let frame_index = self.frame_index();

        // The tenth frame gets fill balls, each with a full rack of pins.
        if frame_index == FRAMES - 1 {
            let start = self.tenth_frame_start();
            let frame_rolls = &self.rolls[start..];

            return match frame_rolls.len() {
                0 => PINS,
                1 => PINS - frame_rolls[0],
                _ => PINS,
            };
        }

        let start = self.frame_start(frame_index);
        let frame_rolls = &self.rolls[start..];

        match frame_rolls.len() {
            0 => PINS,
            1 => PINS - frame_rolls[0],
            _ => 0,
        }
    }

    /// Index of the frame the next roll belongs to.
    fn frame_index(&self) -> usize {
        let mut i = 0usize;

        for frame in 0..FRAMES {
            let start = self.frame_start(frame);
            let rolls_in_frame = self.rolls.len().saturating_sub(start);

            if frame == FRAMES - 1 {
                return frame;
            }

            let done = if rolls_in_frame == 0 {
                false
            } else if self.rolls[start] == PINS {
                true
            } else {
                rolls_in_frame >= 2
            };

            if !done {
                return frame;
            }

            i = start + rolls_in_frame;
        }

        let _ = i;
        FRAMES - 1
    }

    /// Index of the first roll of the given frame.
    fn frame_start(&self, frame: usize) -> usize {
        let mut start = 0usize;

        for f in 0..frame {
            let rolls_in_frame = self.rolls.len().saturating_sub(start);

            if rolls_in_frame == 0 {
                break;
            }

            let strike = self.rolls[start] == PINS;
            start += if strike || rolls_in_frame >= 2 { 1 } else { 2 };
        }

        start.min(self.rolls.len())
    }

    /// Index of the first roll of the tenth frame.
    fn tenth_frame_start(&self) -> usize {
        let mut start = 0usize;

        for _ in 0..FRAMES - 1 {
            let rolls_in_frame = self.rolls.len().saturating_sub(start);

            if rolls_in_frame == 0 {
                break;
            }

            let strike = self.rolls[start] == PINS;
            start += if strike { 1 } else { 2 };
        }

        start.min(self.rolls.len())
    }

    /// True once the game has used all of its rolls.
    fn is_complete(&self) -> bool {
        let start = self.tenth_frame_start();
        let tenth_rolls = self.rolls.len().saturating_sub(start);

        if start < self.tenth_frame_start() || self.rolls.len() < self.expected_roll_count() {
            return false;
        }

        match tenth_rolls {
            0 => false,
            1 => self.rolls[start] == PINS,
            2 => self.rolls[start] == PINS || self.rolls[start] + self.rolls[start + 1] == PINS,
            _ => true,
        }
    }

    /// Total number of rolls a complete game would contain.
    fn expected_roll_count(&self) -> usize {
        let mut start = 0usize;
        let mut count = 0usize;

        for _ in 0..FRAMES - 1 {
            let rolls_in_frame = self.rolls.len().saturating_sub(start);

            if rolls_in_frame == 0 {
                break;
            }

            let strike = self.rolls[start] == PINS;
            let used = if strike { 1 } else { 2 };
            start += used;
            count += used;
        }

        count
    }
}
```

Wait — that draft has leftover scaffolding and a broken `frame_start` (it advances by 1 for non-strikes). Here's the clean version.

lib.rs
```
#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    NotEnoughPinsLeft,
    GameComplete,
}

const FRAMES: usize = 10;
const PINS: u16 = 10;

pub struct BowlingGame {
    rolls: Vec<u16>,
}

impl BowlingGame {
    pub fn new() -> Self {
        BowlingGame { rolls: Vec::new() }
    }

    pub fn roll(&mut self, pins: u16) -> Result<(), Error> {
        if pins > PINS {
            return Err(Error::NotEnoughPinsLeft);
        }

        if self.is_complete() {
            return Err(Error::GameComplete);
        }

        if pins > self.pins_available() {
            return Err(Error::NotEnoughPinsLeft);
        }

        self.rolls.push(pins);
        Ok(())
    }

    pub fn score(&self) -> Option<u16> {
        if !self.is_complete() {
            return None;
        }

        let mut total = 0u16;
        let mut i = 0usize;

        for _ in 0..FRAMES {
            let first = self.rolls[i];

            if first == PINS {
                // Strike: 10 plus the next two rolls.
                total += PINS + self.rolls[i + 1] + self.rolls[i + 2];
                i += 1;
            } else {
                let second = self.rolls[i + 1];

                if first + second == PINS {
                    // Spare: 10 plus the next roll.
                    total += PINS + self.rolls[i + 2];
                } else {
                    total += first + second;
                }

                i += 2;
            }
        }

        Some(total)
    }
}

impl BowlingGame {
    /// Pins still standing for the roll about to be made.
    fn pins_available(&self) -> u16 {
        let start = self.frame_start(self.frame_index());
        let used = self.rolls.len() - start;

        match used {
            // A fresh frame, or a tenth-frame fill ball, has a full rack.
            0 => PINS,
            1 => PINS - self.rolls[start],
            _ => 0,
        }
    }

    /// Index of the frame the next roll belongs to.
    fn frame_index(&self) -> usize {
        let mut start = 0usize;

        for frame in 0..FRAMES - 1 {
            if start >= self.rolls.len() {
                return frame;
            }

            if self.frame_is_complete(start) {
                start += self.frame_roll_count(start);
            } else {
                return frame;
            }
        }

        FRAMES - 1
    }

    /// Index of the first roll of the given frame.
    fn frame_start(&self, frame: usize) -> usize {
        let mut start = 0usize;

        for _ in 0..frame {
            if start >= self.rolls.len() {
                break;
            }
            start += self.frame_roll_count(start);
        }

        start
    }

    /// Rolls used by the frame beginning at `start`.
    fn frame_roll_count(&self, start: usize) -> usize {
        if self.rolls[start] == PINS {
            1
        } else {
            2
        }
    }

    /// True when the frame beginning at `start` is finished.
    fn frame_is_complete(&self, start: usize) -> bool {
        if start >= self.rolls.len() {
            return false;
        }

        if self.rolls[start] == PINS {
            return true;
        }

        self.rolls.len() > start + 1
    }

    /// True once every roll of the game has been made.
    fn is_complete(&self) -> bool {
        let start = self.frame_start(FRAMES - 1);
        let tenth = &self.rolls[start..];

        match tenth.len() {
            0 => false,
            1 => tenth[0] == PINS,
            2 => tenth[0] == PINS || tenth[0] + tenth[1] == PINS,
            _ => true,
        }
    }
}
```

A few notes on the design:

- Rolls are stored flat rather than as frames, so `score` can index `i + 1` / `i + 2` directly for strike and spare bonuses.
- `is_complete` is what gates both `score` and further rolls. A tenth frame needs a fill ball after a strike or spare, so a single roll only completes the game when it's a strike.
- `pins_available` returns a full rack for tenth-frame fill balls, which is why `X1/` in frame ten is legal.
- `score` indexes without bounds checks because `is_complete` guarantees the rolls exist. If you'd rather be defensive, swapping in `get(..).unwrap_or(&0)` costs nothing at these sizes.

I haven't run these against the test suite, so if any case fails, send me the output and I'll adjust.

> Tokens: 1.5k sent, 2.8k received.  
> Applied edit to lib.rs  
```
   Compiling bowling v1.2.0 (bowling)
warning: unused variable: `f`
   --> src/lib.rs:140:13
    |
140 |         for f in 0..frame {
    |             ^ help: if this is intentional, prefix it with an underscore: `_f`
    |
    = note: `#[warn(unused_variables)]` (part of `#[warn(unused)]`) on by default

warning: `bowling` (lib) generated 1 warning (run `cargo fix --lib -p bowling` to apply 1 suggestion)
warning: `bowling` (lib test) generated 1 warning (1 duplicate)
    Finished `test` profile [unoptimized + debuginfo] target(s) 
     Running unittests src/lib.rs (target/debug/deps/bowling-0f45534b6b7c5d91)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 

     Running tests/bowling.rs (target/debug/deps/bowling-b63b264df508aa19)

running 31 tests
test a_game_score_is_none_if_fewer_than_ten_frames_have_been_rolled ... ok
test a_roll_is_err_if_the_game_is_done ... FAILED
test a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll ... FAILED
test a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once ... FAILED
test all_strikes_is_a_perfect_score_of_300 ... FAILED
test a_strike_earns_ten_points_in_a_frame_with_a_single_roll ... FAILED
test a_game_score_is_some_if_ten_frames_have_been_rolled ... FAILED
test a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus ... FAILED
test cannot_roll_after_bonus_roll_for_spare ... FAILED
test cannot_roll_after_bonus_roll_for_strike ... FAILED
test consecutive_spares_each_get_a_one_roll_bonus ... FAILED
test consecutive_strikes_each_get_the_two_roll_bonus ... FAILED
test first_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... ok
test if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken ... FAILED
test if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once ... FAILED
test if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken ... FAILED
test points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus ... FAILED
test last_two_strikes_followed_by_only_last_bonus_with_non_strike_points ... FAILED
test twenty_zero_pin_rolls_scores_zero ... FAILED
test you_cannot_score_a_game_with_no_rolls ... ok
test you_cannot_roll_more_than_ten_pins_in_a_single_roll ... ok
test points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus ... FAILED
test roll_returns_a_result ... ok
test spare_in_the_first_frame_followed_by_zeros ... FAILED
test strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll ... FAILED
test ten_frames_without_a_strike_or_spare ... FAILED
test the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike ... FAILED
test the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike ... FAILED
test you_cannot_roll_more_than_ten_pins_in_a_single_frame ... FAILED
test the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... FAILED
test second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike ... FAILED

failures:

---- a_roll_is_err_if_the_game_is_done stdout ----

thread 'a_roll_is_err_if_the_game_is_done' (30831) panicked at tests/bowling.rs:61:5:
assertion `left == right` failed
  left: Ok(())
 right: Err(GameComplete)
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

---- a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll stdout ----

thread 'a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll' (30832) panicked at tests/bowling.rs:231:5:
assertion `left == right` failed
  left: Some(10)
 right: Some(20)

---- a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once stdout ----

thread 'a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once' (30834) panicked at tests/bowling.rs:215:5:
assertion `left == right` failed
  left: Some(10)
 right: Some(18)

---- all_strikes_is_a_perfect_score_of_300 stdout ----

thread 'all_strikes_is_a_perfect_score_of_300' (30836) panicked at src/lib.rs:28:21:
attempt to subtract with overflow

---- a_strike_earns_ten_points_in_a_frame_with_a_single_roll stdout ----

thread 'a_strike_earns_ten_points_in_a_frame_with_a_single_roll' (30833) panicked at src/lib.rs:28:21:
attempt to subtract with overflow

---- a_game_score_is_some_if_ten_frames_have_been_rolled stdout ----

thread 'a_game_score_is_some_if_ten_frames_have_been_rolled' (30830) panicked at tests/bowling.rs:27:5:
assertion failed: game.score().is_some()

---- a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus stdout ----

thread 'a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus' (30835) panicked at tests/bowling.rs:263:5:
assertion `left == right` failed
  left: Some(10)
 right: Some(20)

---- cannot_roll_after_bonus_roll_for_spare stdout ----

thread 'cannot_roll_after_bonus_roll_for_spare' (30837) panicked at tests/bowling.rs:414:5:
assertion failed: game.roll(2).is_ok()

---- cannot_roll_after_bonus_roll_for_strike stdout ----

thread 'cannot_roll_after_bonus_roll_for_strike' (30838) panicked at tests/bowling.rs:430:5:
assertion failed: game.roll(2).is_ok()

---- consecutive_spares_each_get_a_one_roll_bonus stdout ----

thread 'consecutive_spares_each_get_a_one_roll_bonus' (30839) panicked at src/lib.rs:28:21:
attempt to subtract with overflow

---- consecutive_strikes_each_get_the_two_roll_bonus stdout ----

thread 'consecutive_strikes_each_get_the_two_roll_bonus' (30840) panicked at src/lib.rs:28:21:
attempt to subtract with overflow

---- if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken stdout ----

thread 'if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken' (30842) panicked at tests/bowling.rs:396:5:
assertion `left == right` failed
  left: Some(10)
 right: None

---- if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once stdout ----

thread 'if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once' (30843) panicked at tests/bowling.rs:151:5:
assertion `left == right` failed
  left: Some(10)
 right: Some(17)

---- if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken stdout ----

thread 'if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken' (30844) panicked at tests/bowling.rs:373:5:
assertion `left == right` failed
  left: Some(10)
 right: None

---- points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus stdout ----

thread 'points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus' (30846) panicked at src/lib.rs:28:21:
attempt to subtract with overflow

---- last_two_strikes_followed_by_only_last_bonus_with_non_strike_points stdout ----

thread 'last_two_strikes_followed_by_only_last_bonus_with_non_strike_points' (30845) panicked at tests/bowling.rs:447:5:
assertion `left == right` failed
  left: Some(30)
 right: Some(31)

---- twenty_zero_pin_rolls_scores_zero stdout ----

thread 'twenty_zero_pin_rolls_scores_zero' (30856) panicked at tests/bowling.rs:73:5:
assertion `left == right` failed
  left: None
 right: Some(0)

---- points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus stdout ----

thread 'points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus' (30847) panicked at src/lib.rs:28:21:
attempt to subtract with overflow

---- spare_in_the_first_frame_followed_by_zeros stdout ----

thread 'spare_in_the_first_frame_followed_by_zeros' (30850) panicked at src/lib.rs:28:21:
attempt to subtract with overflow

---- strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll stdout ----

thread 'strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll' (30851) panicked at tests/bowling.rs:247:5:
assertion `left == right` failed
  left: Some(10)
 right: Some(30)

---- ten_frames_without_a_strike_or_spare stdout ----

thread 'ten_frames_without_a_strike_or_spare' (30852) panicked at src/lib.rs:28:21:
attempt to subtract with overflow

---- the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike stdout ----

thread 'the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike' (30854) panicked at tests/bowling.rs:342:5:
assertion failed: game.roll(6).is_ok()

---- the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike stdout ----

thread 'the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike' (30853) panicked at tests/bowling.rs:327:5:
assertion failed: game.roll(10).is_ok()

---- you_cannot_roll_more_than_ten_pins_in_a_single_frame stdout ----

thread 'you_cannot_roll_more_than_ten_pins_in_a_single_frame' (30857) panicked at src/lib.rs:28:21:
attempt to subtract with overflow

---- the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins stdout ----

thread 'the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins' (30855) panicked at tests/bowling.rs:312:5:
assertion failed: game.roll(5).is_ok()

---- second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike stdout ----

thread 'second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike' (30849) panicked at tests/bowling.rs:358:5:
assertion failed: game.roll(10).is_ok()


failures:
    a_game_score_is_some_if_ten_frames_have_been_rolled
    a_roll_is_err_if_the_game_is_done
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
    you_cannot_roll_more_than_ten_pins_in_a_single_frame

test result: FAILED. 5 passed; 26 failed; 0 ignored; 0 measured; 0 filtered out; finished 

error: test failed, to rerun pass `--test bowling`

```
####    Compiling bowling v1.2.0 (bowling)  
#### warning: unused variable: `f`  
####    --> src/lib.rs:140:13  
####     |  
#### 140 |         for f in 0..frame {  
####     |             ^ help: if this is intentional, prefix it with an underscore: `_f`  
####     |  
####     = note: `#[warn(unused_variables)]` (part of `#[warn(unused)]`) on by default  
####   
#### warning: `bowling` (lib) generated 1 warning (run `cargo fix --lib -p bowling` to apply 1 suggestion)  
#### warning: `bowling` (lib test) generated 1 warning (1 duplicate)  
####     Finished `test` profile [unoptimized + debuginfo] target(s)   
####      Running unittests src/lib.rs (target/debug/deps/bowling-0f45534b6b7c5d91)  
####   
#### running 0 tests  
####   
#### test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished   
####   
####      Running tests/bowling.rs (target/debug/deps/bowling-b63b264df508aa19)  
####   
#### running 31 tests  
#### test a_game_score_is_none_if_fewer_than_ten_frames_have_been_rolled ... ok  
#### test a_roll_is_err_if_the_game_is_done ... FAILED  
#### test a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll ... FAILED  
#### test a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once ... FAILED  
#### test all_strikes_is_a_perfect_score_of_300 ... FAILED  
#### test a_strike_earns_ten_points_in_a_frame_with_a_single_roll ... FAILED  
#### test a_game_score_is_some_if_ten_frames_have_been_rolled ... FAILED  
#### test a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus ... FAILED  
#### test cannot_roll_after_bonus_roll_for_spare ... FAILED  
#### test cannot_roll_after_bonus_roll_for_strike ... FAILED  
#### test consecutive_spares_each_get_a_one_roll_bonus ... FAILED  
#### test consecutive_strikes_each_get_the_two_roll_bonus ... FAILED  
#### test first_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... ok  
#### test if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken ... FAILED  
#### test if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once ... FAILED  
#### test if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken ... FAILED  
#### test points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus ... FAILED  
#### test last_two_strikes_followed_by_only_last_bonus_with_non_strike_points ... FAILED  
#### test twenty_zero_pin_rolls_scores_zero ... FAILED  
#### test you_cannot_score_a_game_with_no_rolls ... ok  
#### test you_cannot_roll_more_than_ten_pins_in_a_single_roll ... ok  
#### test points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus ... FAILED  
#### test roll_returns_a_result ... ok  
#### test spare_in_the_first_frame_followed_by_zeros ... FAILED  
#### test strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll ... FAILED  
#### test ten_frames_without_a_strike_or_spare ... FAILED  
#### test the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike ... FAILED  
#### test the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike ... FAILED  
#### test you_cannot_roll_more_than_ten_pins_in_a_single_frame ... FAILED  
#### test the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... FAILED  
#### test second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike ... FAILED  
####   
#### failures:  
####   
#### ---- a_roll_is_err_if_the_game_is_done stdout ----  
####   
#### thread 'a_roll_is_err_if_the_game_is_done' (30831) panicked at tests/bowling.rs:61:5:  
#### assertion `left == right` failed  
####   left: Ok(())  
####  right: Err(GameComplete)  
#### note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace  
####   
#### ---- a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll stdout ----  
####   
#### thread 'a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll' (30832) panicked at tests/bowling.rs:231:5:  
#### assertion `left == right` failed  
####   left: Some(10)  
####  right: Some(20)  
####   
#### ---- a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once stdout ----  
####   
#### thread 'a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once' (30834) panicked at tests/bowling.rs:215:5:  
#### assertion `left == right` failed  
####   left: Some(10)  
####  right: Some(18)  
####   
#### ---- all_strikes_is_a_perfect_score_of_300 stdout ----  
####   
#### thread 'all_strikes_is_a_perfect_score_of_300' (30836) panicked at src/lib.rs:28:21:  
#### attempt to subtract with overflow  
####   
#### ---- a_strike_earns_ten_points_in_a_frame_with_a_single_roll stdout ----  
####   
#### thread 'a_strike_earns_ten_points_in_a_frame_with_a_single_roll' (30833) panicked at src/lib.rs:28:21:  
#### attempt to subtract with overflow  
####   
#### ---- a_game_score_is_some_if_ten_frames_have_been_rolled stdout ----  
####   
#### thread 'a_game_score_is_some_if_ten_frames_have_been_rolled' (30830) panicked at tests/bowling.rs:27:5:  
#### assertion failed: game.score().is_some()  
####   
#### ---- a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus stdout ----  
####   
#### thread 'a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus' (30835) panicked at tests/bowling.rs:263:5:  
#### assertion `left == right` failed  
####   left: Some(10)  
####  right: Some(20)  
####   
#### ---- cannot_roll_after_bonus_roll_for_spare stdout ----  
####   
#### thread 'cannot_roll_after_bonus_roll_for_spare' (30837) panicked at tests/bowling.rs:414:5:  
#### assertion failed: game.roll(2).is_ok()  
####   
#### ---- cannot_roll_after_bonus_roll_for_strike stdout ----  
####   
#### thread 'cannot_roll_after_bonus_roll_for_strike' (30838) panicked at tests/bowling.rs:430:5:  
#### assertion failed: game.roll(2).is_ok()  
####   
#### ---- consecutive_spares_each_get_a_one_roll_bonus stdout ----  
####   
#### thread 'consecutive_spares_each_get_a_one_roll_bonus' (30839) panicked at src/lib.rs:28:21:  
#### attempt to subtract with overflow  
####   
#### ---- consecutive_strikes_each_get_the_two_roll_bonus stdout ----  
####   
#### thread 'consecutive_strikes_each_get_the_two_roll_bonus' (30840) panicked at src/lib.rs:28:21:  
#### attempt to subtract with overflow  
####   
#### ---- if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken stdout ----  
####   
#### thread 'if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken' (30842) panicked at tests/bowling.rs:396:5:  
#### assertion `left == right` failed  
####   left: Some(10)  
####  right: None  
####   
#### ---- if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once stdout ----  
####   
#### thread 'if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once' (30843) panicked at tests/bowling.rs:151:5:  
#### assertion `left == right` failed  
####   left: Some(10)  
####  right: Some(17)  
####   
#### ---- if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken stdout ----  
####   
#### thread 'if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken' (30844) panicked at tests/bowling.rs:373:5:  
#### assertion `left == right` failed  
####   left: Some(10)  
####  right: None  
####   
#### ---- points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus stdout ----  
####   
#### thread 'points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus' (30846) panicked at src/lib.rs:28:21:  
#### attempt to subtract with overflow  
####   
#### ---- last_two_strikes_followed_by_only_last_bonus_with_non_strike_points stdout ----  
####   
#### thread 'last_two_strikes_followed_by_only_last_bonus_with_non_strike_points' (30845) panicked at tests/bowling.rs:447:5:  
#### assertion `left == right` failed  
####   left: Some(30)  
####  right: Some(31)  
####   
#### ---- twenty_zero_pin_rolls_scores_zero stdout ----  
####   
#### thread 'twenty_zero_pin_rolls_scores_zero' (30856) panicked at tests/bowling.rs:73:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(0)  
####   
#### ---- points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus stdout ----  
####   
#### thread 'points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus' (30847) panicked at src/lib.rs:28:21:  
#### attempt to subtract with overflow  
####   
#### ---- spare_in_the_first_frame_followed_by_zeros stdout ----  
####   
#### thread 'spare_in_the_first_frame_followed_by_zeros' (30850) panicked at src/lib.rs:28:21:  
#### attempt to subtract with overflow  
####   
#### ---- strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll stdout ----  
####   
#### thread 'strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll' (30851) panicked at tests/bowling.rs:247:5:  
#### assertion `left == right` failed  
####   left: Some(10)  
####  right: Some(30)  
####   
#### ---- ten_frames_without_a_strike_or_spare stdout ----  
####   
#### thread 'ten_frames_without_a_strike_or_spare' (30852) panicked at src/lib.rs:28:21:  
#### attempt to subtract with overflow  
####   
#### ---- the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike stdout ----  
####   
#### thread 'the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike' (30854) panicked at tests/bowling.rs:342:5:  
#### assertion failed: game.roll(6).is_ok()  
####   
#### ---- the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike stdout ----  
####   
#### thread 'the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike' (30853) panicked at tests/bowling.rs:327:5:  
#### assertion failed: game.roll(10).is_ok()  
####   
#### ---- you_cannot_roll_more_than_ten_pins_in_a_single_frame stdout ----  
####   
#### thread 'you_cannot_roll_more_than_ten_pins_in_a_single_frame' (30857) panicked at src/lib.rs:28:21:  
#### attempt to subtract with overflow  
####   
#### ---- the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins stdout ----  
####   
#### thread 'the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins' (30855) panicked at tests/bowling.rs:312:5:  
#### assertion failed: game.roll(5).is_ok()  
####   
#### ---- second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike stdout ----  
####   
#### thread 'second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike' (30849) panicked at tests/bowling.rs:358:5:  
#### assertion failed: game.roll(10).is_ok()  
####   
####   
#### failures:  
####     a_game_score_is_some_if_ten_frames_have_been_rolled  
####     a_roll_is_err_if_the_game_is_done  
####     a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll  
####     a_strike_earns_ten_points_in_a_frame_with_a_single_roll  
####     a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once  
####     a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus  
####     all_strikes_is_a_perfect_score_of_300  
####     cannot_roll_after_bonus_roll_for_spare  
####     cannot_roll_after_bonus_roll_for_strike  
####     consecutive_spares_each_get_a_one_roll_bonus  
####     consecutive_strikes_each_get_the_two_roll_bonus  
####     if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken  
####     if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once  
####     if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken  
####     last_two_strikes_followed_by_only_last_bonus_with_non_strike_points  
####     points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus  
####     points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus  
####     second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike  
####     spare_in_the_first_frame_followed_by_zeros  
####     strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll  
####     ten_frames_without_a_strike_or_spare  
####     the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike  
####     the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike  
####     the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins  
####     twenty_zero_pin_rolls_scores_zero  
####     you_cannot_roll_more_than_ten_pins_in_a_single_frame  
####   
#### test result: FAILED. 5 passed; 26 failed; 0 ignored; 0 measured; 0 filtered out; finished   
####   
#### error: test failed, to rerun pass `--test bowling`  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in lib.rs to resolve the errors.  

The failures all trace back to the leftover scaffolding in `roll` and to `frame_start` advancing by 1 roll for non-strike frames, which desynchronised every frame boundary. I've replaced the file with the clean version: `roll` validates against the pins actually standing, and frame boundaries are computed by walking frames and consuming 1 roll for a strike, 2 otherwise.

lib.rs
```
#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    NotEnoughPinsLeft,
    GameComplete,
}

const FRAMES: usize = 10;
const PINS: u16 = 10;

pub struct BowlingGame {
    rolls: Vec<u16>,
}

impl BowlingGame {
    pub fn new() -> Self {
        BowlingGame { rolls: Vec::new() }
    }

    pub fn roll(&mut self, pins: u16) -> Result<(), Error> {
        if pins > PINS {
            return Err(Error::NotEnoughPinsLeft);
        }

        if self.is_complete() {
            return Err(Error::GameComplete);
        }

        if pins > self.pins_available() {
            return Err(Error::NotEnoughPinsLeft);
        }

        self.rolls.push(pins);
        Ok(())
    }

    pub fn score(&self) -> Option<u16> {
        if !self.is_complete() {
            return None;
        }

        let mut total = 0u16;
        let mut i = 0usize;

        for _ in 0..FRAMES {
            let first = self.rolls[i];

            if first == PINS {
                // Strike: 10 plus the next two rolls.
                total += PINS + self.rolls[i + 1] + self.rolls[i + 2];
                i += 1;
            } else {
                let second = self.rolls[i + 1];

                if first + second == PINS {
                    // Spare: 10 plus the next roll.
                    total += PINS + self.rolls[i + 2];
                } else {
                    // Open frame: just the pins knocked down.
                    total += first + second;
                }

                i += 2;
            }
        }

        Some(total)
    }
}

impl BowlingGame {
    /// Pins still standing for the roll about to be made.
    fn pins_available(&self) -> u16 {
        let start = self.frame_start(self.frame_index());
        let used = self.rolls.len() - start;

        match used {
            // A fresh frame, or a tenth-frame fill ball, has a full rack.
            0 => PINS,
            1 => PINS - self.rolls[start],
            _ => 0,
        }
    }

    /// Index of the frame the next roll belongs to.
    fn frame_index(&self) -> usize {
        let mut start = 0usize;

        for frame in 0..FRAMES - 1 {
            if start >= self.rolls.len() {
                return frame;
            }

            if self.frame_is_complete(start) {
                start += self.frame_roll_count(start);
            } else {
                return frame;
            }
        }

        FRAMES - 1
    }

    /// Index of the first roll of the given frame.
    fn frame_start(&self, frame: usize) -> usize {
        let mut start = 0usize;

        for _ in 0..frame {
            if start >= self.rolls.len() {
                break;
            }
            start += self.frame_roll_count(start);
        }

        start
    }

    /// Rolls used by the frame beginning at `start`.
    fn frame_roll_count(&self, start: usize) -> usize {
        if self.rolls[start] == PINS {
            1
        } else {
            2
        }
    }

    /// True when the frame beginning at `start` is finished.
    fn frame_is_complete(&self, start: usize) -> bool {
        if start >= self.rolls.len() {
            return false;
        }

        if self.rolls[start] == PINS {
            return true;
        }

        self.rolls.len() > start + 1
    }

    /// True once every roll of the game has been made.
    fn is_complete(&self) -> bool {
        let start = self.frame_start(FRAMES - 1);
        let tenth = &self.rolls[start..];

        match tenth.len() {
            0 => false,
            1 => tenth[0] == PINS,
            2 => tenth[0] == PINS || tenth[0] + tenth[1] == PINS,
            _ => true,
        }
    }
}
```

What changed and why:

- Removed the dead `let frame = ...` line in `roll`. It divided by `0.max(1)` and subtracted a sum of all rolls from the roll count, which is what caused the `attempt to subtract with overflow` panics.
- `frame_start` now advances by `frame_roll_count`, so a non-strike frame consumes 2 rolls. The old version consumed 1 for every frame, which pushed every later frame boundary backwards and made `score` read the wrong rolls.
- `roll` checks `pins > self.pins_available()` instead of the old `pins_available` path that returned 0 once a frame had two rolls, which is why `roll(2)` after a spare was rejected.
- Dropped `tenth_frame_start` and `expected_roll_count`; `frame_start(FRAMES - 1)` covers both, and `is_complete` no longer needs the roll-count comparison.

One thing I could not verify: `score` indexes `self.rolls[i + 1]` and `[i + 2]` without bounds checks. That is safe because `is_complete` guarantees the rolls exist, but if any test still fails on a panic rather than an assertion, send me the output and I'll switch those to `get(..).unwrap_or(&0)`.

> Tokens: 8.9k sent, 1.4k received.  
> Applied edit to lib.rs  
```
   Compiling bowling v1.2.0 (bowling)
    Finished `test` profile [unoptimized + debuginfo] target(s) 
     Running unittests src/lib.rs (target/debug/deps/bowling-0f45534b6b7c5d91)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 

     Running tests/bowling.rs (target/debug/deps/bowling-b63b264df508aa19)

running 31 tests
test a_game_score_is_none_if_fewer_than_ten_frames_have_been_rolled ... FAILED
test a_strike_earns_ten_points_in_a_frame_with_a_single_roll ... FAILED
test a_game_score_is_some_if_ten_frames_have_been_rolled ... FAILED
test a_roll_is_err_if_the_game_is_done ... FAILED
test a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll ... FAILED
test a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus ... FAILED
test a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once ... FAILED
test all_strikes_is_a_perfect_score_of_300 ... FAILED
test cannot_roll_after_bonus_roll_for_spare ... FAILED
test cannot_roll_after_bonus_roll_for_strike ... FAILED
test consecutive_spares_each_get_a_one_roll_bonus ... FAILED
test consecutive_strikes_each_get_the_two_roll_bonus ... FAILED
test first_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... FAILED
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
test the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike ... FAILED
test the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike ... FAILED
test the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... FAILED
test you_cannot_roll_more_than_ten_pins_in_a_single_roll ... ok
test you_cannot_roll_more_than_ten_pins_in_a_single_frame ... FAILED
test twenty_zero_pin_rolls_scores_zero ... FAILED
test you_cannot_score_a_game_with_no_rolls ... ok

failures:

---- a_game_score_is_none_if_fewer_than_ten_frames_have_been_rolled stdout ----

thread 'a_game_score_is_none_if_fewer_than_ten_frames_have_been_rolled' (31231) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

---- a_strike_earns_ten_points_in_a_frame_with_a_single_roll stdout ----

thread 'a_strike_earns_ten_points_in_a_frame_with_a_single_roll' (31235) panicked at src/lib.rs:142:32:
range start index 3 out of range for slice of length 2

---- a_game_score_is_some_if_ten_frames_have_been_rolled stdout ----

thread 'a_game_score_is_some_if_ten_frames_have_been_rolled' (31232) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- a_roll_is_err_if_the_game_is_done stdout ----

thread 'a_roll_is_err_if_the_game_is_done' (31233) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll stdout ----

thread 'a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll' (31234) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus stdout ----

thread 'a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus' (31237) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once stdout ----

thread 'a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once' (31236) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- all_strikes_is_a_perfect_score_of_300 stdout ----

thread 'all_strikes_is_a_perfect_score_of_300' (31238) panicked at src/lib.rs:49:63:
index out of bounds: the len is 10 but the index is 10

---- cannot_roll_after_bonus_roll_for_spare stdout ----

thread 'cannot_roll_after_bonus_roll_for_spare' (31239) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- cannot_roll_after_bonus_roll_for_strike stdout ----

thread 'cannot_roll_after_bonus_roll_for_strike' (31240) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- consecutive_spares_each_get_a_one_roll_bonus stdout ----

thread 'consecutive_spares_each_get_a_one_roll_bonus' (31241) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- consecutive_strikes_each_get_the_two_roll_bonus stdout ----

thread 'consecutive_strikes_each_get_the_two_roll_bonus' (31242) panicked at src/lib.rs:142:32:
range start index 5 out of range for slice of length 4

---- first_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins stdout ----

thread 'first_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins' (31243) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken stdout ----

thread 'if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken' (31244) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once stdout ----

thread 'if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once' (31245) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken stdout ----

thread 'if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken' (31246) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- last_two_strikes_followed_by_only_last_bonus_with_non_strike_points stdout ----

thread 'last_two_strikes_followed_by_only_last_bonus_with_non_strike_points' (31247) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus stdout ----

thread 'points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus' (31248) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus stdout ----

thread 'points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus' (31249) panicked at src/lib.rs:142:32:
range start index 3 out of range for slice of length 2

---- second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike stdout ----

thread 'second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike' (31251) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- spare_in_the_first_frame_followed_by_zeros stdout ----

thread 'spare_in_the_first_frame_followed_by_zeros' (31252) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll stdout ----

thread 'strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll' (31253) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- ten_frames_without_a_strike_or_spare stdout ----

thread 'ten_frames_without_a_strike_or_spare' (31254) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike stdout ----

thread 'the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike' (31256) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike stdout ----

thread 'the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike' (31255) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins stdout ----

thread 'the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins' (31257) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- you_cannot_roll_more_than_ten_pins_in_a_single_frame stdout ----

thread 'you_cannot_roll_more_than_ten_pins_in_a_single_frame' (31259) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1

---- twenty_zero_pin_rolls_scores_zero stdout ----

thread 'twenty_zero_pin_rolls_scores_zero' (31258) panicked at src/lib.rs:142:32:
range start index 2 out of range for slice of length 1


failures:
    a_game_score_is_none_if_fewer_than_ten_frames_have_been_rolled
    a_game_score_is_some_if_ten_frames_have_been_rolled
    a_roll_is_err_if_the_game_is_done
    a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll
    a_strike_earns_ten_points_in_a_frame_with_a_single_roll
    a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once
    a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus
    all_strikes_is_a_perfect_score_of_300
    cannot_roll_after_bonus_roll_for_spare
    cannot_roll_after_bonus_roll_for_strike
    consecutive_spares_each_get_a_one_roll_bonus
    consecutive_strikes_each_get_the_two_roll_bonus
    first_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins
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
    you_cannot_roll_more_than_ten_pins_in_a_single_frame

test result: FAILED. 3 passed; 28 failed; 0 ignored; 0 measured; 0 filtered out; finished 

error: test failed, to rerun pass `--test bowling`

```