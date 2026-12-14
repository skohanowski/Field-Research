
# aider chat started at 2026-12-07 02:13:35

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-hip with whole edit format  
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

Here's the implementation. I'm tracking rolls as a flat list and scoring by walking frames, which handles the tenth-frame bonus rolls naturally.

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
        if pins > 12 {
            return Err(Error::NotEnoughPinsLeft);
        }

        let frame = self.rolls.len() / 3;
        if frame >= 10 {
            return Err(Error::GameComplete);
        }

        let in_frame = self.rolls.len() % 3;
        let frame_start = frame * 3;
        let knocked_in_frame: u16 = self.rolls[frame_start..].iter().sum();

        // First ball of a frame: at most 10 pins.
        if in_frame == 0 && pins > 10 {
            return Err(Error::NotEnoughPinsLeft);
        }

        // Second ball of a frame: can't exceed 10 total, and a strike ends the frame.
        if in_frame == 1 {
            if self.rolls[frame_start] == 10 {
                return Err(Error::NotEnoughPinsLeft);
            }
            if knocked_in_frame + pins > 10 {
                return Err(Error::NotEnoughPinsLeft);
            }
        }

        // Tenth frame: a strike or spare earns bonus balls, capped at three rolls.
        if frame == 9 {
            if in_frame == 2 && knocked_in_frame < 10 {
                return Err(Error::GameComplete);
            }
            if in_frame == 1 && knocked_in_frame + pins > 10 {
                return Err(Error::NotEnoughPinsLeft);
            }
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

        for frame in 0..10 {
            let first = self.rolls[i];

            if first == 10 {
                // Strike: 10 plus the next two balls.
                total += 10 + self.rolls[i + 1] + self.rolls[i + 2];
                i += 1;
            } else {
                let second = self.rolls[i + 1];

                if first + second == 10 {
                    // Spare: 10 plus the next ball.
                    total += 10 + self.rolls[i + 2];
                } else {
                    total += first + second;
                }

                i += 2;
            }

            let _ = frame;
        }

        Some(total)
    }
}

impl BowlingGame {
    fn is_complete(&self) -> bool {
        let frames = self.rolls.len() / 3;

        if frames < 10 {
            return false;
        }

        let tenth_start = 27;
        let tenth: u16 = self.rolls[tenth_start..].iter().sum();

        // A strike or spare in the tenth frame earns bonus balls.
        if self.rolls[tenth_start] == 10 || tenth == 10 {
            self.rolls.len() == 30
        } else {
            self.rolls.len() == 29
        }
    }
}
```

A few notes on the design:

- Rolls are stored flat rather than as frames. The tenth frame's bonus rolls are just extra entries, so scoring walks the list with a cursor instead of indexing by frame.
- `is_complete` checks the tenth frame's pin total to decide whether bonus balls are owed, which is why a perfect game needs 30 rolls and an open tenth needs 29.
- The `pins > 12` guard catches impossible single rolls before any frame logic runs.
- I left a `let _ = frame;` in the scoring loop since the loop variable isn't needed; you can switch to `for _ in 0..10` if you'd rather drop it.

> Tokens: 1.5k sent, 1.0k received.  
> Applied edit to lib.rs  
```
   Compiling bowling v1.2.0 (bowling)
    Finished `test` profile [unoptimized + debuginfo] target(s) 
     Running unittests src/lib.rs (target/debug/deps/bowling-0f45534b6b7c5d91)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 

     Running tests/bowling.rs (target/debug/deps/bowling-b63b264df508aa19)

running 31 tests
test a_roll_is_err_if_the_game_is_done ... FAILED
test a_game_score_is_none_if_fewer_than_ten_frames_have_been_rolled ... ok
test a_game_score_is_some_if_ten_frames_have_been_rolled ... FAILED
test a_strike_earns_ten_points_in_a_frame_with_a_single_roll ... FAILED
test a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll ... FAILED
test a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once ... FAILED
test a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus ... FAILED
test all_strikes_is_a_perfect_score_of_300 ... FAILED
test cannot_roll_after_bonus_roll_for_spare ... FAILED
test cannot_roll_after_bonus_roll_for_strike ... FAILED
test consecutive_spares_each_get_a_one_roll_bonus ... FAILED
test consecutive_strikes_each_get_the_two_roll_bonus ... FAILED
test first_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... ok
test if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once ... FAILED
test if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken ... FAILED
test if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken ... FAILED
test last_two_strikes_followed_by_only_last_bonus_with_non_strike_points ... FAILED
test points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus ... FAILED
test second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike ... FAILED
test roll_returns_a_result ... ok
test spare_in_the_first_frame_followed_by_zeros ... FAILED
test points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus ... FAILED
test strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll ... FAILED
test the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike ... FAILED
test the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... FAILED
test you_cannot_roll_more_than_ten_pins_in_a_single_frame ... ok
test you_cannot_roll_more_than_ten_pins_in_a_single_roll ... ok
test ten_frames_without_a_strike_or_spare ... FAILED
test you_cannot_score_a_game_with_no_rolls ... ok
test the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike ... FAILED
test twenty_zero_pin_rolls_scores_zero ... FAILED

failures:

---- a_roll_is_err_if_the_game_is_done stdout ----

thread 'a_roll_is_err_if_the_game_is_done' (27166) panicked at tests/bowling.rs:61:5:
assertion `left == right` failed
  left: Ok(())
 right: Err(GameComplete)
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

---- a_game_score_is_some_if_ten_frames_have_been_rolled stdout ----

thread 'a_game_score_is_some_if_ten_frames_have_been_rolled' (27165) panicked at tests/bowling.rs:27:5:
assertion failed: game.score().is_some()

---- a_strike_earns_ten_points_in_a_frame_with_a_single_roll stdout ----

thread 'a_strike_earns_ten_points_in_a_frame_with_a_single_roll' (27168) panicked at tests/bowling.rs:165:5:
assertion `left == right` failed
  left: None
 right: Some(10)

---- a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll stdout ----

thread 'a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll' (27167) panicked at tests/bowling.rs:231:5:
assertion `left == right` failed
  left: None
 right: Some(20)

---- a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once stdout ----

thread 'a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once' (27169) panicked at tests/bowling.rs:215:5:
assertion `left == right` failed
  left: None
 right: Some(18)

---- a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus stdout ----

thread 'a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus' (27170) panicked at tests/bowling.rs:263:5:
assertion `left == right` failed
  left: None
 right: Some(20)

---- all_strikes_is_a_perfect_score_of_300 stdout ----

thread 'all_strikes_is_a_perfect_score_of_300' (27171) panicked at tests/bowling.rs:275:5:
assertion `left == right` failed
  left: None
 right: Some(300)

---- cannot_roll_after_bonus_roll_for_spare stdout ----

thread 'cannot_roll_after_bonus_roll_for_spare' (27172) panicked at tests/bowling.rs:416:5:
assertion `left == right` failed
  left: Ok(())
 right: Err(GameComplete)

---- cannot_roll_after_bonus_roll_for_strike stdout ----

thread 'cannot_roll_after_bonus_roll_for_strike' (27173) panicked at tests/bowling.rs:430:5:
assertion failed: game.roll(2).is_ok()

---- consecutive_spares_each_get_a_one_roll_bonus stdout ----

thread 'consecutive_spares_each_get_a_one_roll_bonus' (27174) panicked at tests/bowling.rs:135:5:
assertion `left == right` failed
  left: None
 right: Some(31)

---- consecutive_strikes_each_get_the_two_roll_bonus stdout ----

thread 'consecutive_strikes_each_get_the_two_roll_bonus' (27175) panicked at tests/bowling.rs:199:5:
assertion `left == right` failed
  left: None
 right: Some(81)

---- if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once stdout ----

thread 'if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once' (27178) panicked at tests/bowling.rs:151:5:
assertion `left == right` failed
  left: None
 right: Some(17)

---- if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken stdout ----

thread 'if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken' (27177) panicked at tests/bowling.rs:400:5:
assertion failed: game.score().is_some()

---- if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken stdout ----

thread 'if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken' (27179) panicked at tests/bowling.rs:381:5:
assertion failed: game.score().is_some()

---- last_two_strikes_followed_by_only_last_bonus_with_non_strike_points stdout ----

thread 'last_two_strikes_followed_by_only_last_bonus_with_non_strike_points' (27180) panicked at tests/bowling.rs:447:5:
assertion `left == right` failed
  left: None
 right: Some(31)

---- points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus stdout ----

thread 'points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus' (27181) panicked at tests/bowling.rs:117:5:
assertion `left == right` failed
  left: None
 right: Some(16)

---- second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike stdout ----

thread 'second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike' (27184) panicked at tests/bowling.rs:358:5:
assertion failed: game.roll(10).is_ok()

---- spare_in_the_first_frame_followed_by_zeros stdout ----

thread 'spare_in_the_first_frame_followed_by_zeros' (27185) panicked at tests/bowling.rs:101:5:
assertion `left == right` failed
  left: None
 right: Some(10)

---- points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus stdout ----

thread 'points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus' (27182) panicked at tests/bowling.rs:181:5:
assertion `left == right` failed
  left: None
 right: Some(26)

---- strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll stdout ----

thread 'strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll' (27186) panicked at tests/bowling.rs:247:5:
assertion `left == right` failed
  left: None
 right: Some(30)

---- the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike stdout ----

thread 'the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike' (27189) panicked at tests/bowling.rs:342:5:
assertion failed: game.roll(6).is_ok()

---- the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins stdout ----

thread 'the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins' (27190) panicked at tests/bowling.rs:312:5:
assertion failed: game.roll(5).is_ok()

---- ten_frames_without_a_strike_or_spare stdout ----

thread 'ten_frames_without_a_strike_or_spare' (27187) panicked at tests/bowling.rs:86:5:
assertion `left == right` failed
  left: None
 right: Some(90)

---- the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike stdout ----

thread 'the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike' (27188) panicked at tests/bowling.rs:327:5:
assertion failed: game.roll(10).is_ok()

---- twenty_zero_pin_rolls_scores_zero stdout ----

thread 'twenty_zero_pin_rolls_scores_zero' (27191) panicked at tests/bowling.rs:73:5:
assertion `left == right` failed
  left: None
 right: Some(0)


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

test result: FAILED. 6 passed; 25 failed; 0 ignored; 0 measured; 0 filtered out; finished 

error: test failed, to rerun pass `--test bowling`

```
####    Compiling bowling v1.2.0 (bowling)  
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
#### test a_roll_is_err_if_the_game_is_done ... FAILED  
#### test a_game_score_is_none_if_fewer_than_ten_frames_have_been_rolled ... ok  
#### test a_game_score_is_some_if_ten_frames_have_been_rolled ... FAILED  
#### test a_strike_earns_ten_points_in_a_frame_with_a_single_roll ... FAILED  
#### test a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll ... FAILED  
#### test a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once ... FAILED  
#### test a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus ... FAILED  
#### test all_strikes_is_a_perfect_score_of_300 ... FAILED  
#### test cannot_roll_after_bonus_roll_for_spare ... FAILED  
#### test cannot_roll_after_bonus_roll_for_strike ... FAILED  
#### test consecutive_spares_each_get_a_one_roll_bonus ... FAILED  
#### test consecutive_strikes_each_get_the_two_roll_bonus ... FAILED  
#### test first_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... ok  
#### test if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once ... FAILED  
#### test if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken ... FAILED  
#### test if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken ... FAILED  
#### test last_two_strikes_followed_by_only_last_bonus_with_non_strike_points ... FAILED  
#### test points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus ... FAILED  
#### test second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike ... FAILED  
#### test roll_returns_a_result ... ok  
#### test spare_in_the_first_frame_followed_by_zeros ... FAILED  
#### test points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus ... FAILED  
#### test strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll ... FAILED  
#### test the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike ... FAILED  
#### test the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... FAILED  
#### test you_cannot_roll_more_than_ten_pins_in_a_single_frame ... ok  
#### test you_cannot_roll_more_than_ten_pins_in_a_single_roll ... ok  
#### test ten_frames_without_a_strike_or_spare ... FAILED  
#### test you_cannot_score_a_game_with_no_rolls ... ok  
#### test the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike ... FAILED  
#### test twenty_zero_pin_rolls_scores_zero ... FAILED  
####   
#### failures:  
####   
#### ---- a_roll_is_err_if_the_game_is_done stdout ----  
####   
#### thread 'a_roll_is_err_if_the_game_is_done' (27166) panicked at tests/bowling.rs:61:5:  
#### assertion `left == right` failed  
####   left: Ok(())  
####  right: Err(GameComplete)  
#### note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace  
####   
#### ---- a_game_score_is_some_if_ten_frames_have_been_rolled stdout ----  
####   
#### thread 'a_game_score_is_some_if_ten_frames_have_been_rolled' (27165) panicked at tests/bowling.rs:27:5:  
#### assertion failed: game.score().is_some()  
####   
#### ---- a_strike_earns_ten_points_in_a_frame_with_a_single_roll stdout ----  
####   
#### thread 'a_strike_earns_ten_points_in_a_frame_with_a_single_roll' (27168) panicked at tests/bowling.rs:165:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(10)  
####   
#### ---- a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll stdout ----  
####   
#### thread 'a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll' (27167) panicked at tests/bowling.rs:231:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(20)  
####   
#### ---- a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once stdout ----  
####   
#### thread 'a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once' (27169) panicked at tests/bowling.rs:215:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(18)  
####   
#### ---- a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus stdout ----  
####   
#### thread 'a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus' (27170) panicked at tests/bowling.rs:263:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(20)  
####   
#### ---- all_strikes_is_a_perfect_score_of_300 stdout ----  
####   
#### thread 'all_strikes_is_a_perfect_score_of_300' (27171) panicked at tests/bowling.rs:275:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(300)  
####   
#### ---- cannot_roll_after_bonus_roll_for_spare stdout ----  
####   
#### thread 'cannot_roll_after_bonus_roll_for_spare' (27172) panicked at tests/bowling.rs:416:5:  
#### assertion `left == right` failed  
####   left: Ok(())  
####  right: Err(GameComplete)  
####   
#### ---- cannot_roll_after_bonus_roll_for_strike stdout ----  
####   
#### thread 'cannot_roll_after_bonus_roll_for_strike' (27173) panicked at tests/bowling.rs:430:5:  
#### assertion failed: game.roll(2).is_ok()  
####   
#### ---- consecutive_spares_each_get_a_one_roll_bonus stdout ----  
####   
#### thread 'consecutive_spares_each_get_a_one_roll_bonus' (27174) panicked at tests/bowling.rs:135:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(31)  
####   
#### ---- consecutive_strikes_each_get_the_two_roll_bonus stdout ----  
####   
#### thread 'consecutive_strikes_each_get_the_two_roll_bonus' (27175) panicked at tests/bowling.rs:199:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(81)  
####   
#### ---- if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once stdout ----  
####   
#### thread 'if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once' (27178) panicked at tests/bowling.rs:151:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(17)  
####   
#### ---- if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken stdout ----  
####   
#### thread 'if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken' (27177) panicked at tests/bowling.rs:400:5:  
#### assertion failed: game.score().is_some()  
####   
#### ---- if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken stdout ----  
####   
#### thread 'if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken' (27179) panicked at tests/bowling.rs:381:5:  
#### assertion failed: game.score().is_some()  
####   
#### ---- last_two_strikes_followed_by_only_last_bonus_with_non_strike_points stdout ----  
####   
#### thread 'last_two_strikes_followed_by_only_last_bonus_with_non_strike_points' (27180) panicked at tests/bowling.rs:447:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(31)  
####   
#### ---- points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus stdout ----  
####   
#### thread 'points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus' (27181) panicked at tests/bowling.rs:117:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(16)  
####   
#### ---- second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike stdout ----  
####   
#### thread 'second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike' (27184) panicked at tests/bowling.rs:358:5:  
#### assertion failed: game.roll(10).is_ok()  
####   
#### ---- spare_in_the_first_frame_followed_by_zeros stdout ----  
####   
#### thread 'spare_in_the_first_frame_followed_by_zeros' (27185) panicked at tests/bowling.rs:101:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(10)  
####   
#### ---- points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus stdout ----  
####   
#### thread 'points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus' (27182) panicked at tests/bowling.rs:181:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(26)  
####   
#### ---- strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll stdout ----  
####   
#### thread 'strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll' (27186) panicked at tests/bowling.rs:247:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(30)  
####   
#### ---- the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike stdout ----  
####   
#### thread 'the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike' (27189) panicked at tests/bowling.rs:342:5:  
#### assertion failed: game.roll(6).is_ok()  
####   
#### ---- the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins stdout ----  
####   
#### thread 'the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins' (27190) panicked at tests/bowling.rs:312:5:  
#### assertion failed: game.roll(5).is_ok()  
####   
#### ---- ten_frames_without_a_strike_or_spare stdout ----  
####   
#### thread 'ten_frames_without_a_strike_or_spare' (27187) panicked at tests/bowling.rs:86:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(90)  
####   
#### ---- the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike stdout ----  
####   
#### thread 'the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike' (27188) panicked at tests/bowling.rs:327:5:  
#### assertion failed: game.roll(10).is_ok()  
####   
#### ---- twenty_zero_pin_rolls_scores_zero stdout ----  
####   
#### thread 'twenty_zero_pin_rolls_scores_zero' (27191) panicked at tests/bowling.rs:73:5:  
#### assertion `left == right` failed  
####   left: None  
####  right: Some(0)  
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
####   
#### test result: FAILED. 6 passed; 25 failed; 0 ignored; 0 measured; 0 filtered out; finished   
####   
#### error: test failed, to rerun pass `--test bowling`  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in lib.rs to resolve the errors.  

The failures all trace back to one wrong assumption: I was treating every frame as exactly three rolls. Only the tenth frame can have bonus balls, so frames 1–9 take one roll on a strike and two otherwise. That broke the roll-index arithmetic, the completion check, and the tenth-frame detection.

I rewrote it to track frames explicitly, which makes the roll-count rules and the tenth-frame bonus logic straightforward.

lib.rs
```
#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    NotEnoughPinsLeft,
    GameComplete,
}

/// A single frame. `rolls` holds the balls thrown in that frame, plus any
/// bonus balls in the tenth frame.
#[derive(Debug, Clone)]
struct Frame {
    rolls: Vec<u16>,
}

impl Frame {
    fn new() -> Self {
        Frame { rolls: Vec::new() }
    }

    /// Pins standing before the next ball of this frame.
    fn standing(&self) -> u16 {
        10 - self.rolls.iter().sum::<u16>().min(10)
    }

    /// True once the frame is finished, either by a strike or by two balls.
    fn is_complete(&self) -> bool {
        match self.rolls.len() {
            0 => false,
            1 => self.rolls[0] == 10,
            _ => true,
        }
    }

    /// True when the frame cleared all ten pins, which earns bonus balls in
    /// the tenth frame.
    fn is_cleared(&self) -> bool {
        self.rolls.iter().sum::<u16>() >= 10
    }
}

#[derive(Debug)]
pub struct BowlingGame {
    frames: Vec<Frame>,
}

impl BowlingGame {
    pub fn new() -> Self {
        BowlingGame {
            frames: (0..10).map(|_| Frame::new()).collect(),
        }
    }

    pub fn roll(&mut self, pins: u16) -> Result<(), Error> {
        let frame_index = self.frames.iter().position(|f| !f.is_complete());

        let frame_index = match frame_index {
            Some(index) => index,
            None => return Err(Error::GameComplete),
        };

        let frame = &mut self.frames[frame_index];
        let standing = frame.standing();

        if pins > standing {
            return Err(Error::NotEnoughPinsLeft);
        }

        frame.rolls.push(pins);

        // The tenth frame earns bonus balls when it clears the pins, and those
        // bonus balls are themselves capped at ten pins each.
        if frame_index == 9 && frame.is_cleared() && frame.rolls.len() < 3 {
            let bonus = Frame::new();
            self.frames.push(bonus);
        }

        Ok(())
    }

    pub fn score(&self) -> Option<u16> {
        if !self.is_complete() {
            return None;
        }

        let rolls = self.flat_rolls();
        let mut total = 0u16;
        let mut i = 0usize;

        for _ in 0..10 {
            let first = rolls[i];

            if first == 10 {
                // Strike: ten plus the next two balls.
                total += 10 + rolls[i + 1] + rolls[i + 2];
                i += 1;
            } else {
                let second = rolls[i + 1];

                if first + second == 10 {
                    // Spare: ten plus the next ball.
                    total += 10 + rolls[i + 2];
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
    /// Every ball thrown, in order, with bonus balls left in place.
    fn flat_rolls(&self) -> Vec<u16> {
        self.frames.iter().flat_map(|f| f.rolls.iter().copied()).collect()
    }

    fn is_complete(&self) -> bool {
        let tenth = match self.frames.get(9) {
            Some(frame) => frame,
            None => return false,
        };

        if !tenth.is_complete() {
            return false;
        }

        // A cleared tenth frame still owes its bonus balls.
        if tenth.is_cleared() {
            tenth.rolls.len() == 3
        } else {
            tenth.rolls.len() == 2
        }
    }
}
```

What changed:

- `roll` finds the first incomplete frame instead of dividing a flat roll count by three, so a strike frame ends after one ball.
- Pin validation is now "can't knock down more than what's standing," which covers the single-roll limit, the per-frame limit, and the tenth-frame bonus limits without special cases.
- The tenth frame appends a fresh frame when it clears the pins, so it gets one bonus ball after a spare and two after a strike, and no more than three balls total.
- `is_complete` checks the tenth frame's actual ball count rather than a fixed total, so an open tenth is 29 rolls and a cleared tenth is 30.
- Scoring walks the flattened roll list, which is correct now that bonus balls only appear at the end.

> Tokens: 6.3k sent, 1.2k received.  
> Applied edit to lib.rs  
```
   Compiling bowling v1.2.0 (bowling)
    Finished `test` profile [unoptimized + debuginfo] target(s) 
     Running unittests src/lib.rs (target/debug/deps/bowling-0f45534b6b7c5d91)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 

     Running tests/bowling.rs (target/debug/deps/bowling-b63b264df508aa19)

running 31 tests
test a_game_score_is_none_if_fewer_than_ten_frames_have_been_rolled ... ok
test a_roll_is_err_if_the_game_is_done ... ok
test a_game_score_is_some_if_ten_frames_have_been_rolled ... ok
test a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll ... FAILED
test a_strike_earns_ten_points_in_a_frame_with_a_single_roll ... ok
test a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once ... FAILED
test all_strikes_is_a_perfect_score_of_300 ... FAILED
test a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus ... FAILED
test cannot_roll_after_bonus_roll_for_strike ... ok
test cannot_roll_after_bonus_roll_for_spare ... FAILED
test consecutive_spares_each_get_a_one_roll_bonus ... ok
test consecutive_strikes_each_get_the_two_roll_bonus ... ok
test first_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... ok
test if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken ... FAILED
test if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once ... FAILED
test if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken ... FAILED
test last_two_strikes_followed_by_only_last_bonus_with_non_strike_points ... FAILED
test points_scored_in_the_roll_after_a_spare_are_counted_twice_as_a_bonus ... ok
test roll_returns_a_result ... ok
test points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus ... ok
test spare_in_the_first_frame_followed_by_zeros ... ok
test second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike ... FAILED
test the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike ... FAILED
test strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll ... FAILED
test twenty_zero_pin_rolls_scores_zero ... ok
test you_cannot_roll_more_than_ten_pins_in_a_single_frame ... ok
test you_cannot_roll_more_than_ten_pins_in_a_single_roll ... ok
test ten_frames_without_a_strike_or_spare ... ok
test the_two_balls_after_a_final_strike_cannot_score_an_invalid_number_of_pins ... ok
test the_two_balls_after_a_final_strike_cannot_be_a_non_strike_followed_by_a_strike ... ok
test you_cannot_score_a_game_with_no_rolls ... ok

failures:

---- a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll stdout ----

thread 'a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll' (27704) panicked at tests/bowling.rs:231:5:
assertion `left == right` failed
  left: None
 right: Some(20)
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

---- a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once stdout ----

thread 'a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once' (27706) panicked at tests/bowling.rs:215:5:
assertion `left == right` failed
  left: None
 right: Some(18)

---- all_strikes_is_a_perfect_score_of_300 stdout ----

thread 'all_strikes_is_a_perfect_score_of_300' (27708) panicked at tests/bowling.rs:275:5:
assertion `left == right` failed
  left: None
 right: Some(300)

---- a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus stdout ----

thread 'a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus' (27707) panicked at tests/bowling.rs:263:5:
assertion `left == right` failed
  left: None
 right: Some(20)

---- cannot_roll_after_bonus_roll_for_spare stdout ----

thread 'cannot_roll_after_bonus_roll_for_spare' (27709) panicked at tests/bowling.rs:416:5:
assertion `left == right` failed
  left: Ok(())
 right: Err(GameComplete)

---- if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken stdout ----

thread 'if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken' (27714) panicked at tests/bowling.rs:400:5:
assertion failed: game.score().is_some()

---- if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once stdout ----

thread 'if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once' (27715) panicked at tests/bowling.rs:151:5:
assertion `left == right` failed
  left: None
 right: Some(17)

---- if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken stdout ----

thread 'if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken' (27716) panicked at tests/bowling.rs:381:5:
assertion failed: game.score().is_some()

---- last_two_strikes_followed_by_only_last_bonus_with_non_strike_points stdout ----

thread 'last_two_strikes_followed_by_only_last_bonus_with_non_strike_points' (27717) panicked at tests/bowling.rs:447:5:
assertion `left == right` failed
  left: None
 right: Some(31)

---- second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike stdout ----

thread 'second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike' (27721) panicked at tests/bowling.rs:359:5:
assertion `left == right` failed
  left: Err(GameComplete)
 right: Err(NotEnoughPinsLeft)

---- the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike stdout ----

thread 'the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike' (27725) panicked at tests/bowling.rs:328:5:
assertion failed: game.roll(6).is_ok()

---- strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll stdout ----

thread 'strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll' (27723) panicked at tests/bowling.rs:247:5:
assertion `left == right` failed
  left: None
 right: Some(30)


failures:
    a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll
    a_strike_in_the_last_frame_earns_a_two_roll_bonus_that_is_counted_once
    a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus
    all_strikes_is_a_perfect_score_of_300
    cannot_roll_after_bonus_roll_for_spare
    if_the_last_frame_is_a_spare_you_cannot_create_a_score_before_extra_roll_is_taken
    if_the_last_frame_is_a_spare_you_get_one_extra_roll_that_is_scored_once
    if_the_last_frame_is_a_strike_you_cannot_score_before_the_extra_rolls_are_taken
    last_two_strikes_followed_by_only_last_bonus_with_non_strike_points
    second_bonus_ball_after_a_final_strike_cannot_score_an_invalid_number_of_pins_even_if_first_is_strike
    strikes_with_the_two_roll_bonus_do_not_get_a_bonus_roll
    the_two_balls_after_a_final_strike_can_be_a_strike_and_non_strike

test result: FAILED. 19 passed; 12 failed; 0 ignored; 0 measured; 0 filtered out; finished 

error: test failed, to rerun pass `--test bowling`

```