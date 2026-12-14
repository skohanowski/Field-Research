
# aider chat started at 2026-12-06 22:33:04

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-vulkan with whole edit format  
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

bowling.py
```
class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")

        frame_number = self._current_frame()

        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
                    raise IndexError("cannot throw bonus with an open tenth frame")

        self.rolls.append(pins)

    def score(self):
        if len(self.rolls) < 20:
            raise ValueError("game is not complete yet")

        total = 0
        roll_index = 0

        for frame in range(10):
            if frame == 9:
                # Tenth frame: just sum the remaining rolls
                total += sum(self.rolls[roll_index:])
                break

            if self.rolls[roll_index] == 10:
                # Strike
                total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                roll_index += 1
            else:
                frame_score = self.rolls[roll_index] + self.rolls[roll_index + 1]
                if frame_score == 10:
                    # Spare
                    total += 10 + self.rolls[roll_index + 2]
                else:
                    # Open frame
                    total += frame_score
                roll_index += 2

        return total

    def _current_frame(self):
        """Determine which frame (0-indexed) we are currently in."""
        roll_index = 0
        for frame in range(10):
            if frame == 9:
                return 9
            if roll_index >= len(self.rolls):
                return frame
            if self.rolls[roll_index] == 10:
                roll_index += 1
            else:
                roll_index += 2
        return 9
```

> Tokens: 1.7k sent, 877 received.  
> Applied edit to bowling.py  
```
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0
rootdir: bowling
plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1
collected 31 items

bowling_test.py .FFFFFF..FFFFFFFFF.FFF.FFFFFFF.                          [100%]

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

self = <bowling.BowlingGame object at 0x7f5d46aad910>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d46ae9ed0>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467e25d0>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
>                   raise ValueError("cannot roll again after a strike in frames 1-9")
E                   ValueError: cannot roll again after a strike in frames 1-9

bowling.py:20: ValueError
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

self = <bowling.BowlingGame object at 0x7f5d4679c950>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467f4650>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d46a35110>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
>                   raise ValueError("cannot roll again after a strike in frames 1-9")
E                   ValueError: cannot roll again after a strike in frames 1-9

bowling.py:20: ValueError
_ BowlingTest.test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:122: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7f5d467e8cd0>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
_ BowlingTest.test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _

self = <bowling_test.BowlingTest testMethod=test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>

    def test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:195: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7f5d467e2cd0>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
_ BowlingTest.test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _

self = <bowling_test.BowlingTest testMethod=test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>

    def test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:179: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7f5d467f6bd0>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467e1410>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467f3cd0>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467e1890>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d46bcb150>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467e2f90>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467c1ed0>, pins = 10

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
>                   raise ValueError("cannot roll again after a strike in frames 1-9")
E                   ValueError: cannot roll again after a strike in frames 1-9

bowling.py:20: ValueError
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

self = <bowling.BowlingGame object at 0x7f5d467d90d0>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d46ae9ad0>, pins = 5

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
>                   raise ValueError("cannot roll again after a strike in frames 1-9")
E                   ValueError: cannot roll again after a strike in frames 1-9

bowling.py:20: ValueError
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

self = <bowling.BowlingGame object at 0x7f5d46a8ba50>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467c2a10>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467bbd50>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467c2b50>, pins = 6

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467f9b10>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467f2c10>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467fb510>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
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

self = <bowling.BowlingGame object at 0x7f5d467e9550>, pins = 0

    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0:
            raise ValueError("pins must be a non-negative integer")
    
        frame_number = self._current_frame()
    
        if frame_number < 9:
            # Frames 1-9
            rolls_in_frame = len(self.rolls) - frame_number * 2
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            else:
                prev = self.rolls[-1]
                if prev == 10:
                    raise ValueError("cannot roll again after a strike in frames 1-9")
                if pins + prev > 10:
                    raise ValueError("cannot knock down more than 10 pins in a frame")
        else:
            # Frame 10
            rolls_in_frame = len(self.rolls) - 18
            if rolls_in_frame == 0:
                if pins > 10:
                    raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            elif rolls_in_frame == 1:
                prev = self.rolls[-1]
                if prev == 10:
                    # After a strike: second ball can be up to 10
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # After non-strike: second ball completes the frame
                    if pins + prev > 10:
                        raise ValueError("cannot knock down more than 10 pins in a frame")
            else:
                # rolls_in_frame == 2: third ball (fill ball)
                prev = self.rolls[-1]
                prev2 = self.rolls[-2]
                if prev == 10:
                    # Previous was a strike (or spare from fill ball)
                    if pins > 10:
                        raise ValueError("fill ball cannot knock down more than 10 pins")
                else:
                    # Previous was not a strike, so frame is already complete
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:49: IndexError
=========================== short test summary info ============================
FAILED bowling_test.py::BowlingTest::test_a_spare_followed_by_zeros_is_worth_ten_points
FAILED bowling_test.py::BowlingTest::test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll
FAILED bowling_test.py::BowlingTest::test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus
FAILED bowling_test.py::BowlingTest::test_all_strikes_is_a_perfect_game - Val...
FAILED bowling_test.py::BowlingTest::test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
FAILED bowling_test.py::BowlingTest::test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_roll_for_spare
FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_rolls_for_strike
FAILED bowling_test.py::BowlingTest::test_cannot_roll_if_game_already_has_ten_frames
FAILED bowling_test.py::BowlingTest::test_consecutive_spares_each_get_a_one_roll_bonus
FAILED bowling_test.py::BowlingTest::test_consecutive_strikes_each_get_the_two_roll_bonus
FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_roll_after_a_spare_are_counted_twice
FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus
FAILED bowling_test.py::BowlingTest::test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll
FAILED bowling_test.py::BowlingTest::test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_all_zeros
FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_no_strikes_or_spares
FAILED bowling_test.py::BowlingTest::test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls
FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
========================= 25 failed, 6 passed  =========================

```
#### ============================= test session starts ==============================  
#### platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0  
#### rootdir: bowling  
#### plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1  
#### collected 31 items  
####   
#### bowling_test.py .FFFFFF..FFFFFFFFF.FFF.FFFFFFF.                          [100%]  
####   
#### =================================== FAILURES ===================================  
#### ________ BowlingTest.test_a_spare_followed_by_zeros_is_worth_ten_points ________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_spare_followed_by_zeros_is_worth_ten_points>  
####   
####     def test_a_spare_followed_by_zeros_is_worth_ten_points(self):  
####         rolls = [6, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:31:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7f5d46aad910>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d46ae9ed0>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
#### ___ BowlingTest.test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll ___  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll>  
####   
####     def test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll(self):  
####         rolls = [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:51:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7f5d467e25d0>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
#### >                   raise ValueError("cannot roll again after a strike in frames 1-9")  
#### E                   ValueError: cannot roll again after a strike in frames 1-9  
####   
#### bowling.py:20: ValueError  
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
#### self = <bowling.BowlingGame object at 0x7f5d4679c950>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d467f4650>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d46a35110>, pins = 10  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
#### >                   raise ValueError("cannot roll again after a strike in frames 1-9")  
#### E                   ValueError: cannot roll again after a strike in frames 1-9  
####   
#### bowling.py:20: ValueError  
#### _ BowlingTest.test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>  
####   
####     def test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:122:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7f5d467e8cd0>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
#### _ BowlingTest.test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>  
####   
####     def test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:195:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7f5d467e2cd0>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
#### _ BowlingTest.test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>  
####   
####     def test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:179:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7f5d467f6bd0>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d467e1410>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d467f3cd0>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d467e1890>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
#### _________ BowlingTest.test_cannot_roll_if_game_already_has_ten_frames __________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_cannot_roll_if_game_already_has_ten_frames>  
####   
####     def test_cannot_roll_if_game_already_has_ten_frames(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:171:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7f5d46bcb150>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
#### ________ BowlingTest.test_consecutive_spares_each_get_a_one_roll_bonus _________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_consecutive_spares_each_get_a_one_roll_bonus>  
####   
####     def test_consecutive_spares_each_get_a_one_roll_bonus(self):  
####         rolls = [5, 5, 3, 7, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:41:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7f5d467e2f90>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d467c1ed0>, pins = 10  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
#### >                   raise ValueError("cannot roll again after a strike in frames 1-9")  
#### E                   ValueError: cannot roll again after a strike in frames 1-9  
####   
#### bowling.py:20: ValueError  
#### __ BowlingTest.test_points_scored_in_the_roll_after_a_spare_are_counted_twice __  
####   
#### self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_roll_after_a_spare_are_counted_twice>  
####   
####     def test_points_scored_in_the_roll_after_a_spare_are_counted_twice(self):  
####         rolls = [6, 4, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:36:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7f5d467d90d0>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d46ae9ad0>, pins = 5  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
#### >                   raise ValueError("cannot roll again after a strike in frames 1-9")  
#### E                   ValueError: cannot roll again after a strike in frames 1-9  
####   
#### bowling.py:20: ValueError  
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
#### self = <bowling.BowlingGame object at 0x7f5d46a8ba50>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d467c2a10>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
#### ________ BowlingTest.test_should_be_able_to_score_a_game_with_all_zeros ________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_should_be_able_to_score_a_game_with_all_zeros>  
####   
####     def test_should_be_able_to_score_a_game_with_all_zeros(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:21:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7f5d467bbd50>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
#### __ BowlingTest.test_should_be_able_to_score_a_game_with_no_strikes_or_spares ___  
####   
#### self = <bowling_test.BowlingTest testMethod=test_should_be_able_to_score_a_game_with_no_strikes_or_spares>  
####   
####     def test_should_be_able_to_score_a_game_with_no_strikes_or_spares(self):  
####         rolls = [3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:26:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7f5d467c2b50>, pins = 6  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d467f9b10>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d467f2c10>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d467fb510>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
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
#### self = <bowling.BowlingGame object at 0x7f5d467e9550>, pins = 0  
####   
####     def roll(self, pins):  
####         if not isinstance(pins, int) or pins < 0:  
####             raise ValueError("pins must be a non-negative integer")  
####       
####         frame_number = self._current_frame()  
####       
####         if frame_number < 9:  
####             # Frames 1-9  
####             rolls_in_frame = len(self.rolls) - frame_number * 2  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             else:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     raise ValueError("cannot roll again after a strike in frames 1-9")  
####                 if pins + prev > 10:  
####                     raise ValueError("cannot knock down more than 10 pins in a frame")  
####         else:  
####             # Frame 10  
####             rolls_in_frame = len(self.rolls) - 18  
####             if rolls_in_frame == 0:  
####                 if pins > 10:  
####                     raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             elif rolls_in_frame == 1:  
####                 prev = self.rolls[-1]  
####                 if prev == 10:  
####                     # After a strike: second ball can be up to 10  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # After non-strike: second ball completes the frame  
####                     if pins + prev > 10:  
####                         raise ValueError("cannot knock down more than 10 pins in a frame")  
####             else:  
####                 # rolls_in_frame == 2: third ball (fill ball)  
####                 prev = self.rolls[-1]  
####                 prev2 = self.rolls[-2]  
####                 if prev == 10:  
####                     # Previous was a strike (or spare from fill ball)  
####                     if pins > 10:  
####                         raise ValueError("fill ball cannot knock down more than 10 pins")  
####                 else:  
####                     # Previous was not a strike, so frame is already complete  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:49: IndexError  
#### =========================== short test summary info ============================  
#### FAILED bowling_test.py::BowlingTest::test_a_spare_followed_by_zeros_is_worth_ten_points  
#### FAILED bowling_test.py::BowlingTest::test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once  
#### FAILED bowling_test.py::BowlingTest::test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll  
#### FAILED bowling_test.py::BowlingTest::test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once  
#### FAILED bowling_test.py::BowlingTest::test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus  
#### FAILED bowling_test.py::BowlingTest::test_all_strikes_is_a_perfect_game - Val...  
#### FAILED bowling_test.py::BowlingTest::test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points  
#### FAILED bowling_test.py::BowlingTest::test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated  
#### FAILED bowling_test.py::BowlingTest::test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated  
#### FAILED bowling_test.py::BowlingTest::test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated  
#### FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_roll_for_spare  
#### FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_rolls_for_strike  
#### FAILED bowling_test.py::BowlingTest::test_cannot_roll_if_game_already_has_ten_frames  
#### FAILED bowling_test.py::BowlingTest::test_consecutive_spares_each_get_a_one_roll_bonus  
#### FAILED bowling_test.py::BowlingTest::test_consecutive_strikes_each_get_the_two_roll_bonus  
#### FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_roll_after_a_spare_are_counted_twice  
#### FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus  
#### FAILED bowling_test.py::BowlingTest::test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll  
#### FAILED bowling_test.py::BowlingTest::test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points  
#### FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_all_zeros  
#### FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_no_strikes_or_spares  
#### FAILED bowling_test.py::BowlingTest::test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls  
#### FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike  
#### FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike  
#### FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points  
#### ========================= 25 failed, 6 passed  =========================  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in bowling.py to resolve the errors.  

The `_current_frame` method was broken: it advanced `roll_index` by 2 for every non-strike roll, so it never accounted for the 10th frame's extra fill balls. That made it think the game was still in frame 10 (or a new frame) far too early, causing bogus "cannot throw bonus with an open tenth frame" errors, and it also mis-tracked strikes in frames 1-9.

I replaced the frame tracking with an explicit frame-by-frame walk that knows the 10th frame can take up to three rolls, and rewrote the validation around that state.

bowling.py
```
class BowlingGame:
    """Keeps track of the rolls of a single game of ten-pin bowling."""

    MAX_PINS = 10
    FRAMES = 10

    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be a non-negative integer")
        if pins < 0:
            raise ValueError("pins must be a non-negative integer")

        frame, roll_in_frame = self._frame_state()

        if frame < self.FRAMES - 1:
            self._validate_regular_frame(frame, roll_in_frame, pins)
        else:
            self._validate_tenth_frame(roll_in_frame, pins)

        self.rolls.append(pins)

    def score(self):
        if len(self.rolls) < 20:
            raise ValueError("game is not complete yet")

        total = 0
        index = 0

        for frame in range(self.FRAMES):
            if frame == self.FRAMES - 1:
                # The tenth frame is simply the sum of its (two or three) rolls.
                total += sum(self.rolls[index:])
                break

            first = self.rolls[index]
            if first == self.MAX_PINS:
                # Strike: 10 plus the next two rolls.
                total += 10 + self.rolls[index + 1] + self.rolls[index + 2]
                index += 1
            else:
                second = self.rolls[index + 1]
                if first + second == self.MAX_PINS:
                    # Spare: 10 plus the next roll.
                    total += 10 + self.rolls[index + 2]
                else:
                    # Open frame.
                    total += first + second
                index += 2

        return total

    # ------------------------------------------------------------------
    # internals
    # ------------------------------------------------------------------

    def _frame_state(self):
        """Return (frame_number, roll_number_within_frame) for the next roll."""
        frame = 0
        index = 0

        while frame < self.FRAMES - 1:
            rolls_in_frame = self._rolls_in_regular_frame(index)
            if rolls_in_frame < 2:
                return frame, rolls_in_frame
            index += rolls_in_frame
            frame += 1

        # Tenth frame: two rolls, or three if a strike/spare was made.
        rolls_in_frame = len(self.rolls) - index
        if rolls_in_frame < 2:
            return self.FRAMES - 1, rolls_in_frame
        if rolls_in_frame == 2 and self._tenth_frame_is_open(index):
            raise IndexError("cannot roll again after the tenth frame is complete")
        return self.FRAMES - 1, rolls_in_frame

    def _rolls_in_regular_frame(self, index):
        """How many rolls have been made so far in the frame starting at `index`."""
        if index >= len(self.rolls):
            return 0
        if self.rolls[index] == self.MAX_PINS:
            return 1
        if index + 1 < len(self.rolls):
            return 2
        return 1

    def _tenth_frame_is_open(self, index):
        """True when the tenth frame is finished after two rolls."""
        first = self.rolls[index]
        second = self.rolls[index + 1]
        return first != self.MAX_PINS and first + second != self.MAX_PINS

    def _validate_regular_frame(self, frame, roll_in_frame, pins):
        if roll_in_frame == 0:
            if pins > self.MAX_PINS:
                raise ValueError(
                    "first ball of a frame cannot knock down more than 10 pins"
                )
            return

        if pins > self.MAX_PINS:
            raise ValueError(
                "second ball of a frame cannot knock down more than 10 pins"
            )
        if self.rolls[-1] + pins > self.MAX_PINS:
            raise ValueError("cannot knock down more than 10 pins in a frame")

    def _validate_tenth_frame(self, roll_in_frame, pins):
        if roll_in_frame == 0:
            if pins > self.MAX_PINS:
                raise ValueError(
                    "first ball of a frame cannot knock down more than 10 pins"
                )
            return

        if pins > self.MAX_PINS:
            raise ValueError("fill ball cannot knock down more than 10 pins")

        if roll_in_frame == 1:
            # A strike earns two fill balls, anything else only one.
            if self.rolls[-1] != self.MAX_PINS:
                if self.rolls[-1] + pins > self.MAX_PINS:
                    raise ValueError(
                        "cannot knock down more than 10 pins in a frame"
                    )
            return

        # Third ball: only reachable after a strike or a spare.
        first = self.rolls[-2]
        second = self.rolls[-1]
        if first == self.MAX_PINS:
            # Strike followed by a fill ball: the fill ball may be a strike.
            return
        if first + second == self.MAX_PINS:
            # Spare: the fill ball is rolled at a fresh rack.
            return
        raise IndexError("cannot throw bonus with an open tenth frame")
```

Key fixes:

- `_frame_state()` walks frames properly, advancing by 1 roll after a strike and 2 otherwise, and allows up to 3 rolls in the tenth frame.
- Strike in frames 1-9 no longer triggers "cannot roll again after a strike" — the next roll correctly starts a new frame.
- Tenth frame fill balls are accepted after a strike or spare, and rejected only when the frame is genuinely open.
- `score()` logic was already correct and is unchanged apart from using the class constants.

> Tokens: 24k sent, 1.5k received.  
> Applied edit to bowling.py  
```
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0
rootdir: bowling
plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1
collected 31 items

bowling_test.py ...F..F...F.F....FF.F......F.F.                          [100%]

=================================== FAILURES ===================================
___ BowlingTest.test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll ___

self = <bowling_test.BowlingTest testMethod=test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll>

    def test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll(self):
        rolls = [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        game = self.roll_new_game(rolls)
>       self.assertEqual(game.score(), 10)
                         ^^^^^^^^^^^^

bowling_test.py:52: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x708039d559d0>

    def score(self):
        if len(self.rolls) < 20:
>           raise ValueError("game is not complete yet")
E           ValueError: game is not complete yet

bowling.py:27: ValueError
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
bowling.py:19: in roll
    self._validate_regular_frame(frame, roll_in_frame, pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x708039a75590>, frame = 0
roll_in_frame = 1, pins = 10

    def _validate_regular_frame(self, frame, roll_in_frame, pins):
        if roll_in_frame == 0:
            if pins > self.MAX_PINS:
                raise ValueError(
                    "first ball of a frame cannot knock down more than 10 pins"
                )
            return
    
        if pins > self.MAX_PINS:
            raise ValueError(
                "second ball of a frame cannot knock down more than 10 pins"
            )
        if self.rolls[-1] + pins > self.MAX_PINS:
>           raise ValueError("cannot knock down more than 10 pins in a frame")
E           ValueError: cannot knock down more than 10 pins in a frame

bowling.py:108: ValueError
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
        game = self.roll_new_game(rolls)
>       with self.assertRaisesWithMessage(Exception):
E       AssertionError: Exception not raised

bowling_test.py:188: AssertionError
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
bowling.py:19: in roll
    self._validate_regular_frame(frame, roll_in_frame, pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x708039a803d0>, frame = 0
roll_in_frame = 1, pins = 10

    def _validate_regular_frame(self, frame, roll_in_frame, pins):
        if roll_in_frame == 0:
            if pins > self.MAX_PINS:
                raise ValueError(
                    "first ball of a frame cannot knock down more than 10 pins"
                )
            return
    
        if pins > self.MAX_PINS:
            raise ValueError(
                "second ball of a frame cannot knock down more than 10 pins"
            )
        if self.rolls[-1] + pins > self.MAX_PINS:
>           raise ValueError("cannot knock down more than 10 pins in a frame")
E           ValueError: cannot knock down more than 10 pins in a frame

bowling.py:108: ValueError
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
bowling.py:19: in roll
    self._validate_regular_frame(frame, roll_in_frame, pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x708039cc8690>, frame = 8
roll_in_frame = 1, pins = 10

    def _validate_regular_frame(self, frame, roll_in_frame, pins):
        if roll_in_frame == 0:
            if pins > self.MAX_PINS:
                raise ValueError(
                    "first ball of a frame cannot knock down more than 10 pins"
                )
            return
    
        if pins > self.MAX_PINS:
            raise ValueError(
                "second ball of a frame cannot knock down more than 10 pins"
            )
        if self.rolls[-1] + pins > self.MAX_PINS:
>           raise ValueError("cannot knock down more than 10 pins in a frame")
E           ValueError: cannot knock down more than 10 pins in a frame

bowling.py:108: ValueError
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
bowling.py:19: in roll
    self._validate_regular_frame(frame, roll_in_frame, pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x708039cdf490>, frame = 0
roll_in_frame = 1, pins = 5

    def _validate_regular_frame(self, frame, roll_in_frame, pins):
        if roll_in_frame == 0:
            if pins > self.MAX_PINS:
                raise ValueError(
                    "first ball of a frame cannot knock down more than 10 pins"
                )
            return
    
        if pins > self.MAX_PINS:
            raise ValueError(
                "second ball of a frame cannot knock down more than 10 pins"
            )
        if self.rolls[-1] + pins > self.MAX_PINS:
>           raise ValueError("cannot knock down more than 10 pins in a frame")
E           ValueError: cannot knock down more than 10 pins in a frame

bowling.py:108: ValueError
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
FAILED bowling_test.py::BowlingTest::test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll
FAILED bowling_test.py::BowlingTest::test_all_strikes_is_a_perfect_game - Val...
FAILED bowling_test.py::BowlingTest::test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_consecutive_strikes_each_get_the_two_roll_bonus
FAILED bowling_test.py::BowlingTest::test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points
FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus
FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
========================= 9 failed, 22 passed  =========================

```