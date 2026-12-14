
# aider chat started at 2026-12-07 04:26:28

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-hip with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added bowling.py to the chat.  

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
#### # Instructions append  
####   
#### ## Exception messages  
####   
#### Sometimes it is necessary to [raise an exception](https://docs.python.org/3/tutorial/errors.html#raising-exceptions). When you do this, you should always include a **meaningful error message** to indicate what the source of the error is. This makes your code more readable and helps significantly with debugging. For situations where you know that the error source will be a certain type, you can choose to raise one of the [built in error types](https://docs.python.org/3/library/exceptions.html#base-classes), but should still include a meaningful message.  
####   
#### This particular exercise requires that you use the [raise statement](https://docs.python.org/3/reference/simple_stmts.html#the-raise-statement) to "throw" an error when the scoring or playing rules are not followed. The tests will only pass if you both `raise` the `exception` and include a message with it.  
####   
#### To raise a `ValueError` with a message, write the message as an argument to the `exception` type:  
####   
#### ```python  
#### # example when a bonus is attempted with an open frame  
#### raise IndexError("cannot throw bonus with an open tenth frame")  
####   
#### # example when fill balls are invalid  
#### raise ValueError("invalid fill balls")  
#### ```  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: bowling.py  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

I'll implement the bowling game scoring logic.

**Approach:**
- Store every roll in a flat list.
- Walk the list frame by frame (10 frames), detecting strikes (10 pins on one roll), spares (two rolls summing to 10), and open frames.
- Add bonus pins for strikes/spares from subsequent rolls.
- The 10th frame simply sums its rolls (fill balls included, no extra bonuses).
- Raise `ValueError` for invalid pin counts, too many rolls in a frame, or scoring an incomplete game.

bowling.py
```
class BowlingGame:
    def __init__(self):
        self._rolls = []

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")

        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2

        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")

        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
                raise ValueError("a frame cannot have more than 10 pins")
            rolls.append(pins)

    def score(self):
        rolls = self._rolls
        if len(rolls) < 20:
            raise ValueError("cannot score an incomplete game")

        total = 0
        index = 0

        for frame in range(10):
            if index >= len(rolls):
                raise ValueError("cannot score an incomplete game")

            if frame == 9:
                # Tenth frame: just sum the remaining rolls (fill balls included).
                total += sum(rolls[index:])
                break

            if rolls[index] == 10:
                # Strike.
                total += 10 + self._bonus(index + 1, 2)
                index += 1
            elif rolls[index] + rolls[index + 1] == 10:
                # Spare.
                total += 10 + self._bonus(index + 2, 1)
                index += 2
            else:
                # Open frame.
                total += rolls[index] + rolls[index + 1]
                index += 2

        return total

    def _bonus(self, start, count):
        """Sum up to `count` rolls starting at index `start`."""
        return sum(self._rolls[start:start + count])
```

**Notes on the implementation:**

- `roll()` validates that pins are a non-negative integer and that no frame exceeds 10 pins, raising `ValueError` with a meaningful message.
- Rolls are stored flat; frame boundaries are derived from the list length.
- `score()` requires at least 20 rolls (a full game) and raises `ValueError` otherwise.
- Strikes add `10 + next two rolls`, spares add `10 + next roll`, open frames add their two rolls.
- The tenth frame just sums all remaining rolls, which naturally handles `X1/` (20) and `XXX` (30) without granting further fill balls.

> Tokens: 1.7k sent, 827 received.  
> Applied edit to bowling.py  
```
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0
rootdir: bowling
plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1
collected 31 items

bowling_test.py ..FFFFF...F.FFF..FF.FF.F..FFFF.                          [100%]

=================================== FAILURES ===================================
_ BowlingTest.test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once _

self = <bowling_test.BowlingTest testMethod=test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once>

    def test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 7]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:46: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af3cd5410>, pins = 7

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
>           raise ValueError("cannot roll after the tenth frame is complete")
E           ValueError: cannot roll after the tenth frame is complete

bowling.py:17: ValueError
___ BowlingTest.test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll ___

self = <bowling_test.BowlingTest testMethod=test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll>

    def test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll(self):
        rolls = [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        game = self.roll_new_game(rolls)
>       self.assertEqual(game.score(), 10)
                         ^^^^^^^^^^^^

bowling_test.py:52: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af39f5850>

    def score(self):
        rolls = self._rolls
        if len(rolls) < 20:
>           raise ValueError("cannot score an incomplete game")
E           ValueError: cannot score an incomplete game

bowling.py:33: ValueError
_ BowlingTest.test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once _

self = <bowling_test.BowlingTest testMethod=test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once>

    def test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 1]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:70: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af39bfe90>, pins = 7

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
_ BowlingTest.test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus _

self = <bowling_test.BowlingTest testMethod=test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus>

    def test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:92: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af39e4650>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
>           raise ValueError("cannot roll after the tenth frame is complete")
E           ValueError: cannot roll after the tenth frame is complete

bowling.py:17: ValueError
________________ BowlingTest.test_all_strikes_is_a_perfect_game ________________

self = <bowling_test.BowlingTest testMethod=test_all_strikes_is_a_perfect_game>

    def test_all_strikes_is_a_perfect_game(self):
        rolls = [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:97: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af39e1250>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
_ BowlingTest.test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _

self = <bowling_test.BowlingTest testMethod=test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>

    def test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3]
        game = self.roll_new_game(rolls)
>       with self.assertRaisesWithMessage(Exception):
E       AssertionError: Exception not raised

bowling_test.py:196: AssertionError
_ BowlingTest.test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _

self = <bowling_test.BowlingTest testMethod=test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>

    def test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:187: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af3c728d0>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
___________ BowlingTest.test_cannot_roll_after_bonus_roll_for_spare ____________

self = <bowling_test.BowlingTest testMethod=test_cannot_roll_after_bonus_roll_for_spare>

    def test_cannot_roll_after_bonus_roll_for_spare(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 2]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:201: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af39f59d0>, pins = 2

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
>           raise ValueError("cannot roll after the tenth frame is complete")
E           ValueError: cannot roll after the tenth frame is complete

bowling.py:17: ValueError
__________ BowlingTest.test_cannot_roll_after_bonus_rolls_for_strike ___________

self = <bowling_test.BowlingTest testMethod=test_cannot_roll_after_bonus_rolls_for_strike>

    def test_cannot_roll_after_bonus_rolls_for_strike(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 3, 2]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:207: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af39d18d0>, pins = 3

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
_______ BowlingTest.test_consecutive_strikes_each_get_the_two_roll_bonus _______

self = <bowling_test.BowlingTest testMethod=test_consecutive_strikes_each_get_the_two_roll_bonus>

    def test_consecutive_strikes_each_get_the_two_roll_bonus(self):
        rolls = [10, 10, 10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:63: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af39f5b50>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
_ BowlingTest.test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points _

self = <bowling_test.BowlingTest testMethod=test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points>

    def test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 0, 1]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:85: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af3a1bb10>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
_ BowlingTest.test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus _

self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus>

    def test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus(
        self,
    ):
        rolls = [10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:58: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af39e0fd0>, pins = 5

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
_ BowlingTest.test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll _

self = <bowling_test.BowlingTest testMethod=test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll>

    def test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 3]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:75: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af3a1fed0>, pins = 7

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
_ BowlingTest.test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:153: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af3d02410>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
___ BowlingTest.test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls ____

self = <bowling_test.BowlingTest testMethod=test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls>

    def test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:80: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af39e28d0>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
_ BowlingTest.test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike _

self = <bowling_test.BowlingTest testMethod=test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike>

    def test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 6]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:145: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af3a0c710>, pins = 6

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
_ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike _

self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike>

    def test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 6]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:138: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af39e3fd0>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
_ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 5]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:130: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x706af3d02710>, pins = 5

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a frame cannot have more than 10 pins")
    
        rolls = self._rolls
        frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2
    
        if frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if len(rolls) % 2 == 0:
            # First roll of a frame.
            if pins > 10:
                raise ValueError("a single roll cannot knock down more than 10 pins")
            rolls.append(pins)
        else:
            # Second roll of the current frame.
            if rolls[-1] + pins > 10:
>               raise ValueError("a frame cannot have more than 10 pins")
E               ValueError: a frame cannot have more than 10 pins

bowling.py:27: ValueError
=========================== short test summary info ============================
FAILED bowling_test.py::BowlingTest::test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll
FAILED bowling_test.py::BowlingTest::test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus
FAILED bowling_test.py::BowlingTest::test_all_strikes_is_a_perfect_game - Val...
FAILED bowling_test.py::BowlingTest::test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_roll_for_spare
FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_rolls_for_strike
FAILED bowling_test.py::BowlingTest::test_consecutive_strikes_each_get_the_two_roll_bonus
FAILED bowling_test.py::BowlingTest::test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points
FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus
FAILED bowling_test.py::BowlingTest::test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll
FAILED bowling_test.py::BowlingTest::test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
FAILED bowling_test.py::BowlingTest::test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls
FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
======================== 18 failed, 13 passed  =========================

```
#### ============================= test session starts ==============================  
#### platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0  
#### rootdir: bowling  
#### plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1  
#### collected 31 items  
####   
#### bowling_test.py ..FFFFF...F.FFF..FF.FF.F..FFFF.                          [100%]  
####   
#### =================================== FAILURES ===================================  
#### _ BowlingTest.test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once>  
####   
####     def test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 7]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:46:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af3cd5410>, pins = 7  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
#### >           raise ValueError("cannot roll after the tenth frame is complete")  
#### E           ValueError: cannot roll after the tenth frame is complete  
####   
#### bowling.py:17: ValueError  
#### ___ BowlingTest.test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll ___  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll>  
####   
####     def test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll(self):  
####         rolls = [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
####         game = self.roll_new_game(rolls)  
#### >       self.assertEqual(game.score(), 10)  
####                          ^^^^^^^^^^^^  
####   
#### bowling_test.py:52:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af39f5850>  
####   
####     def score(self):  
####         rolls = self._rolls  
####         if len(rolls) < 20:  
#### >           raise ValueError("cannot score an incomplete game")  
#### E           ValueError: cannot score an incomplete game  
####   
#### bowling.py:33: ValueError  
#### _ BowlingTest.test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once>  
####   
####     def test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 1]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:70:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af39bfe90>, pins = 7  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### _ BowlingTest.test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus>  
####   
####     def test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:92:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af39e4650>, pins = 10  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
#### >           raise ValueError("cannot roll after the tenth frame is complete")  
#### E           ValueError: cannot roll after the tenth frame is complete  
####   
#### bowling.py:17: ValueError  
#### ________________ BowlingTest.test_all_strikes_is_a_perfect_game ________________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_all_strikes_is_a_perfect_game>  
####   
####     def test_all_strikes_is_a_perfect_game(self):  
####         rolls = [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:97:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af39e1250>, pins = 10  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### _ BowlingTest.test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>  
####   
####     def test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3]  
####         game = self.roll_new_game(rolls)  
#### >       with self.assertRaisesWithMessage(Exception):  
#### E       AssertionError: Exception not raised  
####   
#### bowling_test.py:196: AssertionError  
#### _ BowlingTest.test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>  
####   
####     def test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:187:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af3c728d0>, pins = 10  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### ___________ BowlingTest.test_cannot_roll_after_bonus_roll_for_spare ____________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_cannot_roll_after_bonus_roll_for_spare>  
####   
####     def test_cannot_roll_after_bonus_roll_for_spare(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 2]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:201:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af39f59d0>, pins = 2  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
#### >           raise ValueError("cannot roll after the tenth frame is complete")  
#### E           ValueError: cannot roll after the tenth frame is complete  
####   
#### bowling.py:17: ValueError  
#### __________ BowlingTest.test_cannot_roll_after_bonus_rolls_for_strike ___________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_cannot_roll_after_bonus_rolls_for_strike>  
####   
####     def test_cannot_roll_after_bonus_rolls_for_strike(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 3, 2]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:207:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af39d18d0>, pins = 3  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### _______ BowlingTest.test_consecutive_strikes_each_get_the_two_roll_bonus _______  
####   
#### self = <bowling_test.BowlingTest testMethod=test_consecutive_strikes_each_get_the_two_roll_bonus>  
####   
####     def test_consecutive_strikes_each_get_the_two_roll_bonus(self):  
####         rolls = [10, 10, 10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:63:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af39f5b50>, pins = 10  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### _ BowlingTest.test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points>  
####   
####     def test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 0, 1]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:85:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af3a1bb10>, pins = 10  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### _ BowlingTest.test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus>  
####   
####     def test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus(  
####         self,  
####     ):  
####         rolls = [10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:58:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af39e0fd0>, pins = 5  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### _ BowlingTest.test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll>  
####   
####     def test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 3]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:75:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af3a1fed0>, pins = 7  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### _ BowlingTest.test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>  
####   
####     def test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:153:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af3d02410>, pins = 10  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### ___ BowlingTest.test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls ____  
####   
#### self = <bowling_test.BowlingTest testMethod=test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls>  
####   
####     def test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:80:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af39e28d0>, pins = 10  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### _ BowlingTest.test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike>  
####   
####     def test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 6]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:145:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af3a0c710>, pins = 6  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### _ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike>  
####   
####     def test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 6]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:138:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af39e3fd0>, pins = 10  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### _ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>  
####   
####     def test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 5]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:130:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x706af3d02710>, pins = 5  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or isinstance(pins, bool):  
####             raise ValueError("pins must be an integer")  
####         if pins < 0:  
####             raise ValueError("negative pins blocked")  
####         if pins > 10:  
####             raise ValueError("a frame cannot have more than 10 pins")  
####       
####         rolls = self._rolls  
####         frame = len(rolls) // 2 if len(rolls) % 2 == 0 else (len(rolls) - 1) // 2  
####       
####         if frame >= 10:  
####             raise ValueError("cannot roll after the tenth frame is complete")  
####       
####         if len(rolls) % 2 == 0:  
####             # First roll of a frame.  
####             if pins > 10:  
####                 raise ValueError("a single roll cannot knock down more than 10 pins")  
####             rolls.append(pins)  
####         else:  
####             # Second roll of the current frame.  
####             if rolls[-1] + pins > 10:  
#### >               raise ValueError("a frame cannot have more than 10 pins")  
#### E               ValueError: a frame cannot have more than 10 pins  
####   
#### bowling.py:27: ValueError  
#### =========================== short test summary info ============================  
#### FAILED bowling_test.py::BowlingTest::test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once  
#### FAILED bowling_test.py::BowlingTest::test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll  
#### FAILED bowling_test.py::BowlingTest::test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once  
#### FAILED bowling_test.py::BowlingTest::test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus  
#### FAILED bowling_test.py::BowlingTest::test_all_strikes_is_a_perfect_game - Val...  
#### FAILED bowling_test.py::BowlingTest::test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated  
#### FAILED bowling_test.py::BowlingTest::test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated  
#### FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_roll_for_spare  
#### FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_rolls_for_strike  
#### FAILED bowling_test.py::BowlingTest::test_consecutive_strikes_each_get_the_two_roll_bonus  
#### FAILED bowling_test.py::BowlingTest::test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points  
#### FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus  
#### FAILED bowling_test.py::BowlingTest::test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll  
#### FAILED bowling_test.py::BowlingTest::test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points  
#### FAILED bowling_test.py::BowlingTest::test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls  
#### FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike  
#### FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike  
#### FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points  
#### ======================== 18 failed, 13 passed  =========================  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in bowling.py to resolve the errors.  

The failures all come from the same root cause: I was treating every roll as a "frame roll" and enforcing a 10-pin cap per frame. That's wrong for **strikes** (a strike is a single roll of 10 that ends the frame) and for the **tenth frame**, where a strike/spare earns extra fill balls that are scored independently (so `10, 10` and `10, 6` are both legal there).

**Changes made:**

1. **Frame tracking** – replaced the fragile `len(rolls) // 2` arithmetic with an explicit `_frame` counter plus a `_rolls_in_frame` counter, so a strike correctly ends a frame after one roll.
2. **Pin cap only applies to the second roll of a non-tenth frame** – a strike (first roll = 10) is always legal, and the tenth frame has no cap because its fill balls are independent throws.
3. **Tenth frame allows up to three rolls** – one extra roll after a spare, two extra after a strike; a third roll after a spare is rejected.
4. **`score()` now validates completeness properly** – it requires 10 completed frames and checks that the tenth frame has enough rolls (2 for an open frame, 3 after a strike or spare), raising `ValueError` otherwise.
5. **Scoring** – frames 1–9 use strike/spare/open logic with bonuses from subsequent rolls; the tenth frame simply sums its own rolls.

bowling.py
```
class BowlingGame:
    """Keeps track of the score of a game of bowling."""

    def __init__(self):
        self._rolls = []
        self._frame = 0
        self._rolls_in_frame = 0

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")

        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")

        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18

            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
                    raise ValueError("cannot throw bonus with an open tenth frame")
            elif rolls_in_tenth_frame == 2:
                first = self._rolls[18]
                second = self._rolls[19]
                if first == 10:
                    # Strike then a fill ball: a second fill ball is earned
                    # whether or not that fill ball was itself a strike.
                    self._rolls.append(pins)
                elif first + second == 10:
                    # Spare followed by its single fill ball: no more rolls.
                    raise ValueError("cannot roll after the tenth frame is complete")
                else:
                    raise ValueError("cannot throw bonus with an open tenth frame")
            else:
                raise ValueError("cannot roll after the tenth frame is complete")

    def score(self):
        rolls = self._rolls
        self._validate_complete()

        total = 0
        index = 0

        for frame in range(9):
            if rolls[index] == 10:
                # Strike: ten plus the next two rolls.
                total += 10 + self._bonus(index + 1, 2)
                index += 1
            elif rolls[index] + rolls[index + 1] == 10:
                # Spare: ten plus the next roll.
                total += 10 + self._bonus(index + 2, 1)
                index += 2
            else:
                # Open frame.
                total += rolls[index] + rolls[index + 1]
                index += 2

        # Tenth frame: the total number of pins knocked down in that frame,
        # including any fill balls. No further bonuses apply.
        total += sum(rolls[18:])

        return total

    def _end_frame(self):
        self._rolls_in_frame = 0
        self._frame += 1

    def _validate_complete(self):
        if self._frame < 10:
            raise ValueError("cannot score an incomplete game")

        rolls_in_tenth_frame = len(self._rolls) - 18
        if rolls_in_tenth_frame < 2:
            raise ValueError("cannot score an incomplete game")

        first = self._rolls[18]
        second = self._rolls[19]

        if first == 10:
            # A strike earns two fill balls.
            if rolls_in_tenth_frame < 3:
                raise ValueError("cannot score an incomplete game")
        elif first + second == 10:
            # A spare earns one fill ball.
            if rolls_in_tenth_frame < 3:
                raise ValueError("cannot score an incomplete game")
        elif rolls_in_tenth_frame > 2:
            raise ValueError("invalid fill balls")

    def _bonus(self, start, count):
        """Sum up to `count` rolls starting at index `start`."""
        return sum(self._rolls[start:start + count])
```

> Tokens: 13k sent, 1.5k received.  
> Applied edit to bowling.py  
```
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0
rootdir: bowling
plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1
collected 31 items

bowling_test.py .FFFFFF......F.FFFFFFF..FFFFFF.                          [100%]

=================================== FAILURES ===================================
________ BowlingTest.test_a_spare_followed_by_zeros_is_worth_ten_points ________

self = <bowling_test.BowlingTest testMethod=test_a_spare_followed_by_zeros_is_worth_ten_points>

    def test_a_spare_followed_by_zeros_is_worth_ten_points(self):
        rolls = [6, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:31: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665da5690>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
>                   raise ValueError("cannot throw bonus with an open tenth frame")
E                   ValueError: cannot throw bonus with an open tenth frame

bowling.py:51: ValueError
_ BowlingTest.test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once _

self = <bowling_test.BowlingTest testMethod=test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once>

    def test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 7]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:46: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665a7be50>, pins = 7

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
                    raise ValueError("cannot throw bonus with an open tenth frame")
            elif rolls_in_tenth_frame == 2:
                first = self._rolls[18]
                second = self._rolls[19]
                if first == 10:
                    # Strike then a fill ball: a second fill ball is earned
                    # whether or not that fill ball was itself a strike.
                    self._rolls.append(pins)
                elif first + second == 10:
                    # Spare followed by its single fill ball: no more rolls.
>                   raise ValueError("cannot roll after the tenth frame is complete")
E                   ValueError: cannot roll after the tenth frame is complete

bowling.py:61: ValueError
___ BowlingTest.test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll ___

self = <bowling_test.BowlingTest testMethod=test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll>

    def test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll(self):
        rolls = [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:51: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665da5fd0>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
                    raise ValueError("cannot throw bonus with an open tenth frame")
            elif rolls_in_tenth_frame == 2:
                first = self._rolls[18]
                second = self._rolls[19]
                if first == 10:
                    # Strike then a fill ball: a second fill ball is earned
                    # whether or not that fill ball was itself a strike.
                    self._rolls.append(pins)
                elif first + second == 10:
                    # Spare followed by its single fill ball: no more rolls.
                    raise ValueError("cannot roll after the tenth frame is complete")
                else:
                    raise ValueError("cannot throw bonus with an open tenth frame")
            else:
>               raise ValueError("cannot roll after the tenth frame is complete")
E               ValueError: cannot roll after the tenth frame is complete

bowling.py:65: ValueError
_ BowlingTest.test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once _

self = <bowling_test.BowlingTest testMethod=test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once>

    def test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 1]
        game = self.roll_new_game(rolls)
>       self.assertEqual(game.score(), 18)
                         ^^^^^^^^^^^^

bowling_test.py:71: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling.py:69: in score
    self._validate_complete()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665ae1610>

    def _validate_complete(self):
        if self._frame < 10:
>           raise ValueError("cannot score an incomplete game")
E           ValueError: cannot score an incomplete game

bowling.py:100: ValueError
_ BowlingTest.test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus _

self = <bowling_test.BowlingTest testMethod=test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus>

    def test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:92: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665adb010>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
                    raise ValueError("cannot throw bonus with an open tenth frame")
            elif rolls_in_tenth_frame == 2:
                first = self._rolls[18]
                second = self._rolls[19]
                if first == 10:
                    # Strike then a fill ball: a second fill ball is earned
                    # whether or not that fill ball was itself a strike.
                    self._rolls.append(pins)
                elif first + second == 10:
                    # Spare followed by its single fill ball: no more rolls.
>                   raise ValueError("cannot roll after the tenth frame is complete")
E                   ValueError: cannot roll after the tenth frame is complete

bowling.py:61: ValueError
________________ BowlingTest.test_all_strikes_is_a_perfect_game ________________

self = <bowling_test.BowlingTest testMethod=test_all_strikes_is_a_perfect_game>

    def test_all_strikes_is_a_perfect_game(self):
        rolls = [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:97: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665af0f90>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
                    raise ValueError("cannot throw bonus with an open tenth frame")
            elif rolls_in_tenth_frame == 2:
                first = self._rolls[18]
                second = self._rolls[19]
                if first == 10:
                    # Strike then a fill ball: a second fill ball is earned
                    # whether or not that fill ball was itself a strike.
                    self._rolls.append(pins)
                elif first + second == 10:
                    # Spare followed by its single fill ball: no more rolls.
                    raise ValueError("cannot roll after the tenth frame is complete")
                else:
                    raise ValueError("cannot throw bonus with an open tenth frame")
            else:
>               raise ValueError("cannot roll after the tenth frame is complete")
E               ValueError: cannot roll after the tenth frame is complete

bowling.py:65: ValueError
___________ BowlingTest.test_cannot_roll_after_bonus_roll_for_spare ____________

self = <bowling_test.BowlingTest testMethod=test_cannot_roll_after_bonus_roll_for_spare>

    def test_cannot_roll_after_bonus_roll_for_spare(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 2]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:201: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665adabd0>, pins = 2

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
                    raise ValueError("cannot throw bonus with an open tenth frame")
            elif rolls_in_tenth_frame == 2:
                first = self._rolls[18]
                second = self._rolls[19]
                if first == 10:
                    # Strike then a fill ball: a second fill ball is earned
                    # whether or not that fill ball was itself a strike.
                    self._rolls.append(pins)
                elif first + second == 10:
                    # Spare followed by its single fill ball: no more rolls.
>                   raise ValueError("cannot roll after the tenth frame is complete")
E                   ValueError: cannot roll after the tenth frame is complete

bowling.py:61: ValueError
_________ BowlingTest.test_cannot_roll_if_game_already_has_ten_frames __________

self = <bowling_test.BowlingTest testMethod=test_cannot_roll_if_game_already_has_ten_frames>

    def test_cannot_roll_if_game_already_has_ten_frames(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:171: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665af6ad0>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
>                   raise ValueError("cannot throw bonus with an open tenth frame")
E                   ValueError: cannot throw bonus with an open tenth frame

bowling.py:51: ValueError
________ BowlingTest.test_consecutive_spares_each_get_a_one_roll_bonus _________

self = <bowling_test.BowlingTest testMethod=test_consecutive_spares_each_get_a_one_roll_bonus>

    def test_consecutive_spares_each_get_a_one_roll_bonus(self):
        rolls = [5, 5, 3, 7, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:41: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665da65d0>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
>                   raise ValueError("cannot throw bonus with an open tenth frame")
E                   ValueError: cannot throw bonus with an open tenth frame

bowling.py:51: ValueError
_______ BowlingTest.test_consecutive_strikes_each_get_the_two_roll_bonus _______

self = <bowling_test.BowlingTest testMethod=test_consecutive_strikes_each_get_the_two_roll_bonus>

    def test_consecutive_strikes_each_get_the_two_roll_bonus(self):
        rolls = [10, 10, 10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:63: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665af2d50>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
                    raise ValueError("cannot throw bonus with an open tenth frame")
            elif rolls_in_tenth_frame == 2:
                first = self._rolls[18]
                second = self._rolls[19]
                if first == 10:
                    # Strike then a fill ball: a second fill ball is earned
                    # whether or not that fill ball was itself a strike.
                    self._rolls.append(pins)
                elif first + second == 10:
                    # Spare followed by its single fill ball: no more rolls.
                    raise ValueError("cannot roll after the tenth frame is complete")
                else:
                    raise ValueError("cannot throw bonus with an open tenth frame")
            else:
>               raise ValueError("cannot roll after the tenth frame is complete")
E               ValueError: cannot roll after the tenth frame is complete

bowling.py:65: ValueError
_ BowlingTest.test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points _

self = <bowling_test.BowlingTest testMethod=test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points>

    def test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 0, 1]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:85: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665aeb190>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
                    raise ValueError("cannot throw bonus with an open tenth frame")
            elif rolls_in_tenth_frame == 2:
                first = self._rolls[18]
                second = self._rolls[19]
                if first == 10:
                    # Strike then a fill ball: a second fill ball is earned
                    # whether or not that fill ball was itself a strike.
                    self._rolls.append(pins)
                elif first + second == 10:
                    # Spare followed by its single fill ball: no more rolls.
                    raise ValueError("cannot roll after the tenth frame is complete")
                else:
                    raise ValueError("cannot throw bonus with an open tenth frame")
            else:
>               raise ValueError("cannot roll after the tenth frame is complete")
E               ValueError: cannot roll after the tenth frame is complete

bowling.py:65: ValueError
__ BowlingTest.test_points_scored_in_the_roll_after_a_spare_are_counted_twice __

self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_roll_after_a_spare_are_counted_twice>

    def test_points_scored_in_the_roll_after_a_spare_are_counted_twice(self):
        rolls = [6, 4, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:36: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665d7b050>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
>                   raise ValueError("cannot throw bonus with an open tenth frame")
E                   ValueError: cannot throw bonus with an open tenth frame

bowling.py:51: ValueError
_ BowlingTest.test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus _

self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus>

    def test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus(
        self,
    ):
        rolls = [10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:58: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665d13c10>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
                    raise ValueError("cannot throw bonus with an open tenth frame")
            elif rolls_in_tenth_frame == 2:
                first = self._rolls[18]
                second = self._rolls[19]
                if first == 10:
                    # Strike then a fill ball: a second fill ball is earned
                    # whether or not that fill ball was itself a strike.
                    self._rolls.append(pins)
                elif first + second == 10:
                    # Spare followed by its single fill ball: no more rolls.
                    raise ValueError("cannot roll after the tenth frame is complete")
                else:
                    raise ValueError("cannot throw bonus with an open tenth frame")
            else:
>               raise ValueError("cannot roll after the tenth frame is complete")
E               ValueError: cannot roll after the tenth frame is complete

bowling.py:65: ValueError
_ BowlingTest.test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll _

self = <bowling_test.BowlingTest testMethod=test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll>

    def test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 3]
        game = self.roll_new_game(rolls)
>       self.assertEqual(game.score(), 20)
                         ^^^^^^^^^^^^

bowling_test.py:76: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling.py:69: in score
    self._validate_complete()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665ad8d10>

    def _validate_complete(self):
        if self._frame < 10:
>           raise ValueError("cannot score an incomplete game")
E           ValueError: cannot score an incomplete game

bowling.py:100: ValueError
________ BowlingTest.test_should_be_able_to_score_a_game_with_all_zeros ________

self = <bowling_test.BowlingTest testMethod=test_should_be_able_to_score_a_game_with_all_zeros>

    def test_should_be_able_to_score_a_game_with_all_zeros(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:21: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665ae3910>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
>                   raise ValueError("cannot throw bonus with an open tenth frame")
E                   ValueError: cannot throw bonus with an open tenth frame

bowling.py:51: ValueError
__ BowlingTest.test_should_be_able_to_score_a_game_with_no_strikes_or_spares ___

self = <bowling_test.BowlingTest testMethod=test_should_be_able_to_score_a_game_with_no_strikes_or_spares>

    def test_should_be_able_to_score_a_game_with_no_strikes_or_spares(self):
        rolls = [3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:26: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665a6d090>, pins = 6

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("negative pins blocked")
        if pins > 10:
            raise ValueError("a single roll cannot knock down more than 10 pins")
    
        if self._frame >= 10:
            raise ValueError("cannot roll after the tenth frame is complete")
    
        if self._frame < 9:
            # Frames one through nine: at most two rolls, and the pair
            # cannot exceed ten pins unless the first roll was a strike.
            if self._rolls_in_frame == 0:
                self._rolls.append(pins)
                self._rolls_in_frame = 1
                if pins == 10:
                    # Strike: the frame is over after a single roll.
                    self._end_frame()
            else:
                if self._rolls[-1] + pins > 10:
                    raise ValueError("a frame cannot have more than 10 pins")
                self._rolls.append(pins)
                self._end_frame()
        else:
            # Tenth frame: a strike or a spare earns fill balls, which are
            # thrown at a freshly reset rack, so there is no ten pin cap.
            rolls_in_tenth_frame = len(self._rolls) - 18
    
            if rolls_in_tenth_frame == 0:
                self._rolls.append(pins)
            elif rolls_in_tenth_frame == 1:
                first = self._rolls[18]
                if first == 10:
                    # Strike on the first ball: two fill balls are earned.
                    self._rolls.append(pins)
                elif first + pins == 10:
                    # Spare: one fill ball is earned.
                    self._rolls.append(pins)
                else:
                    # Open frame: the game is over.
>                   raise ValueError("cannot throw bonus with an open tenth frame")
E                   ValueError: cannot throw bonus with an open tenth frame

bowling.py:51: ValueError
___ BowlingTest.test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls ____

self = <bowling_test.BowlingTest testMethod=test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls>

    def test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 10]
        game = self.roll_new_game(rolls)
>       self.assertEqual(game.score(), 30)
                         ^^^^^^^^^^^^

bowling_test.py:81: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling.py:69: in score
    self._validate_complete()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665a78a90>

    def _validate_complete(self):
        if self._frame < 10:
>           raise ValueError("cannot score an incomplete game")
E           ValueError: cannot score an incomplete game

bowling.py:100: ValueError
_ BowlingTest.test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike _

self = <bowling_test.BowlingTest testMethod=test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike>

    def test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 6]
        game = self.roll_new_game(rolls)
>       with self.assertRaisesWithMessage(Exception):
E       AssertionError: Exception not raised

bowling_test.py:146: AssertionError
_ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike _

self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike>

    def test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 6]
        game = self.roll_new_game(rolls)
>       self.assertEqual(game.score(), 26)
                         ^^^^^^^^^^^^

bowling_test.py:139: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling.py:69: in score
    self._validate_complete()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x73e665abf050>

    def _validate_complete(self):
        if self._frame < 10:
>           raise ValueError("cannot score an incomplete game")
E           ValueError: cannot score an incomplete game

bowling.py:100: ValueError
_ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 5]
        game = self.roll_new_game(rolls)
>       with self.assertRaisesWithMessage(Exception):
E       AssertionError: Exception not raised

bowling_test.py:131: AssertionError
=========================== short test summary info ============================
FAILED bowling_test.py::BowlingTest::test_a_spare_followed_by_zeros_is_worth_ten_points
FAILED bowling_test.py::BowlingTest::test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll
FAILED bowling_test.py::BowlingTest::test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus
FAILED bowling_test.py::BowlingTest::test_all_strikes_is_a_perfect_game - Val...
FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_roll_for_spare
FAILED bowling_test.py::BowlingTest::test_cannot_roll_if_game_already_has_ten_frames
FAILED bowling_test.py::BowlingTest::test_consecutive_spares_each_get_a_one_roll_bonus
FAILED bowling_test.py::BowlingTest::test_consecutive_strikes_each_get_the_two_roll_bonus
FAILED bowling_test.py::BowlingTest::test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points
FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_roll_after_a_spare_are_counted_twice
FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus
FAILED bowling_test.py::BowlingTest::test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll
FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_all_zeros
FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_no_strikes_or_spares
FAILED bowling_test.py::BowlingTest::test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls
FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
======================== 20 failed, 11 passed  =========================

```