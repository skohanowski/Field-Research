
# aider chat started at 2026-12-07 04:31:23

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-hip with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added poker.go to the chat.  

#### # Instructions  
####   
#### Pick the best hand(s) from a list of poker hands.  
####   
#### See [wikipedia][poker-hands] for an overview of poker hands.  
####   
#### [poker-hands]: https://en.wikipedia.org/wiki/List_of_poker_hands  
#### # Instructions append  
####   
#### Your function will receive an array of strings. Each string represents  
#### a hand composed of 5 cards separated by spaces. A card is represented  
#### by a number and its suit.  
####   
#### You are to return an array containing either the best hand or, in case  
#### of a tie, the best hands. Each hand should be a string in the same  
#### format as given to you initially as input.  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: poker.go  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

I'll implement a poker hand evaluator that determines the best hand(s) from a list of 5-card poker hands.

poker.go
```go
package poker

import (
	"errors"
	"sort"
	"strconv"
	"strings"
)

var rankMap = map[byte]int{
	'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7,
	'8': 8, '9': 9, 'T': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14,
}

// Hand categories (higher = better)
const (
	StraightFlush = 9
	FourOfAKind   = 8
	FullHouse     = 7
	Flush         = 6
	Straight      = 5
	ThreeOfAKind  = 4
	TwoPair       = 3
	OnePair       = 2
	HighCard      = 1
)

type handScore struct {
	category int
	tiebreak []int
	hand     string
}

func BestHand(hands []string) ([]string, error) {
	if len(hands) == 0 {
		return nil, errors.New("no hands provided")
	}

	var scores []handScore

	for _, hand := range hands {
		score, err := evaluateHand(hand)
		if err != nil {
			return nil, err
		}
		scores = append(scores, score)
	}

	// Sort by score descending
	sort.Slice(scores, func(i, j int) bool {
		if scores[i].category != scores[j].category {
			return scores[i].category > scores[j].category
		}
		for k := range scores[i].tiebreak {
			if scores[i].tiebreak[k] != scores[j].tiebreak[k] {
				return scores[i].tiebreak[k] > scores[j].tiebreak[k]
			}
		}
		return false
	})

	// Find all hands tied for best
	best := scores[0]
	var result []string
	for _, s := range scores {
		if s.category != best.category {
			break
		}
		tiebreakMatch := true
		for k := range best.tiebreak {
			if s.tiebreak[k] != best.tiebreak[k] {
				tiebreakMatch = false
				break
			}
		}
		if tiebreakMatch {
			result = append(result, s.hand)
		}
	}

	return result, nil
}

func evaluateHand(hand string) (handScore, error) {
	cards := strings.Fields(hand)
	if len(cards) != 5 {
		return handScore{}, errors.New("hand must have exactly 5 cards")
	}

	ranks := make([]int, 5)
	suits := make([]byte, 5)

	for i, card := range cards {
		if len(card) != 2 {
			return handScore{}, errors.New("invalid card format: " + card)
		}
		rank, ok := rankMap[card[0]]
		if !ok {
			return handScore{}, errors.New("invalid rank: " + string(card[0]))
		}
		ranks[i] = rank
		suits[i] = card[1]
	}

	// Sort ranks for easier analysis
	sortedRanks := make([]int, 5)
	copy(sortedRanks, ranks)
	sort.Sort(sort.Reverse(sort.IntSlice(sortedRanks)))

	// Count rank occurrences
	rankCount := make(map[int]int)
	for _, r := range ranks {
		rankCount[r]++
	}

	// Check for flush
	isFlush := true
	for i := 1; i < 5; i++ {
		if suits[i] != suits[0] {
			isFlush = false
			break
		}
	}

	// Check for straight
	isStraight := false
	highStraight := 0

	// Normal straight check
	straight := true
	for i := 1; i < 5; i++ {
		if sortedRanks[i] != sortedRanks[i-1]-1 {
			straight = false
			break
		}
	}
	if straight {
		isStraight = true
		highStraight = sortedRanks[0]
	}

	// Check for wheel (A-2-3-4-5)
	if !isStraight {
		if sortedRanks[0] == 14 && sortedRanks[1] == 5 && sortedRanks[2] == 4 &&
			sortedRanks[3] == 3 && sortedRanks[4] == 2 {
			isStraight = true
			highStraight = 5
		}
	}

	// Count groups by frequency
	counts := make(map[int][]int)
	for rank, count := range rankCount {
		counts[count] = append(counts[count], rank)
	}
	for count := range counts {
		sort.Sort(sort.Reverse(sort.IntSlice(counts[count])))
	}

	// Determine hand category and tiebreakers
	var category int
	var tiebreak []int

	switch {
	case isFlush && isStraight:
		category = StraightFlush
		tiebreak = []int{highStraight}

	case rankCount[14] == 1 && rankCount[5] == 1 && rankCount[4] == 1 && rankCount[3] == 1 && rankCount[2] == 1 && isStraight:
		// This is the wheel straight flush case, already handled above
		category = StraightFlush
		tiebreak = []int{5}

	case len(counts[4]) > 0:
		category = FourOfAKind
		quad := counts[4][0]
		kicker := 0
		for r, c := range rankCount {
			if c == 1 {
				kicker = r
				break
			}
		}
		tiebreak = []int{quad, kicker}

	case len(counts[3]) > 0 && len(counts[2]) > 0:
		category = FullHouse
		trip := counts[3][0]
		dPair := counts[2][0]
		tiebreak = []int{trip, dPair}

	case isFlush:
		category = Flush
		tiebreak = sortedRanks

	case isStraight:
		category = Straight
		tiebreak = []int{highStraight}

	case len(counts[3]) > 0:
		category = ThreeOfAKind
		trip := counts[3][0]
		kickers := []int{}
		for r, c := range rankCount {
			if c == 1 {
				kickers = append(kickers, r)
			}
		}
		sort.Sort(sort.Reverse(sort.IntSlice(kickers)))
		tiebreak = append([]int{trip}, kickers...)

	case len(counts[2]) >= 2:
		category = TwoPair
		high := counts[2][0]
		low := counts[2][1]
		kicker := 0
		for r, c := range rankCount {
			if c == 1 {
				kicker = r
				break
			}
		}
		tiebreak = []int{high, low, kicker}

	case len(counts[2]) == 1:
		category = OnePair
		pair := counts[2][0]
		kickers := []int{}
		for r, c := range rankCount {
			if c == 1 {
				kickers = append(kickers, r)
			}
		}
		sort.Sort(sort.Reverse(sort.IntSlice(kickers)))
		tiebreak = append([]int{pair}, kickers...)

	default:
		category = HighCard
		tiebreak = sortedRanks
	}

	return handScore{category: category, tiebreak: tiebreak, hand: hand}, nil
}
```

This implementation:

1. **Parses each hand** - extracts ranks and suits from the card strings
2. **Evaluates hand categories** - identifies straight flush, four of a kind, full house, flush, straight, three of a kind, two pair, one pair, and high card
3. **Handles tiebreakers** - uses appropriate tiebreaking logic for each hand type (high card, pair rank, kickers, etc.)
4. **Detects the wheel** - recognizes A-2-3-4-5 as a valid straight with 5 as the high card
5. **Returns all tied best hands** - if multiple hands have identical strength, returns all of them

The function returns an error if the input is malformed (wrong number of cards, invalid rank characters, etc.).

> Tokens: 932 sent, 2.0k received.  
> Applied edit to poker.go  
```
# poker [poker.test]
./poker.go:6:2: "strconv" imported and not used
FAIL	poker [build failed]
FAIL

```
#### # poker [poker.test]  
#### ./poker.go:6:2: "strconv" imported and not used  
#### FAIL	poker [build failed]  
#### FAIL  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in poker.go to resolve the errors.  

The error is simply that `strconv` is imported but never used. I've removed it from the import block.

poker.go
```go
package poker

import (
	"errors"
	"sort"
	"strings"
)

var rankMap = map[byte]int{
	'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7,
	'8': 8, '9': 9, 'T': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14,
}

// Hand categories (higher = better)
const (
	StraightFlush = 9
	FourOfAKind   = 8
	FullHouse     = 7
	Flush         = 6
	Straight      = 5
	ThreeOfAKind  = 4
	TwoPair       = 3
	OnePair       = 2
	HighCard      = 1
)

type handScore struct {
	category int
	tiebreak []int
	hand     string
}

func BestHand(hands []string) ([]string, error) {
	if len(hands) == 0 {
		return nil, errors.New("no hands provided")
	}

	var scores []handScore

	for _, hand := range hands {
		score, err := evaluateHand(hand)
		if err != nil {
			return nil, err
		}
		scores = append(scores, score)
	}

	// Sort by score descending
	sort.Slice(scores, func(i, j int) bool {
		if scores[i].category != scores[j].category {
			return scores[i].category > scores[j].category
		}
		for k := range scores[i].tiebreak {
			if scores[i].tiebreak[k] != scores[j].tiebreak[k] {
				return scores[i].tiebreak[k] > scores[j].tiebreak[k]
			}
		}
		return false
	})

	// Find all hands tied for best
	best := scores[0]
	var result []string
	for _, s := range scores {
		if s.category != best.category {
			break
		}
		tiebreakMatch := true
		for k := range best.tiebreak {
			if s.tiebreak[k] != best.tiebreak[k] {
				tiebreakMatch = false
				break
			}
		}
		if tiebreakMatch {
			result = append(result, s.hand)
		}
	}

	return result, nil
}

func evaluateHand(hand string) (handScore, error) {
	cards := strings.Fields(hand)
	if len(cards) != 5 {
		return handScore{}, errors.New("hand must have exactly 5 cards")
	}

	ranks := make([]int, 5)
	suits := make([]byte, 5)

	for i, card := range cards {
		if len(card) != 2 {
			return handScore{}, errors.New("invalid card format: " + card)
		}
		rank, ok := rankMap[card[0]]
		if !ok {
			return handScore{}, errors.New("invalid rank: " + string(card[0]))
		}
		ranks[i] = rank
		suits[i] = card[1]
	}

	// Sort ranks for easier analysis
	sortedRanks := make([]int, 5)
	copy(sortedRanks, ranks)
	sort.Sort(sort.Reverse(sort.IntSlice(sortedRanks)))

	// Count rank occurrences
	rankCount := make(map[int]int)
	for _, r := range ranks {
		rankCount[r]++
	}

	// Check for flush
	isFlush := true
	for i := 1; i < 5; i++ {
		if suits[i] != suits[0] {
			isFlush = false
			break
		}
	}

	// Check for straight
	isStraight := false
	highStraight := 0

	// Normal straight check
	straight := true
	for i := 1; i < 5; i++ {
		if sortedRanks[i] != sortedRanks[i-1]-1 {
			straight = false
			break
		}
	}
	if straight {
		isStraight = true
		highStraight = sortedRanks[0]
	}

	// Check for wheel (A-2-3-4-5)
	if !isStraight {
		if sortedRanks[0] == 14 && sortedRanks[1] == 5 && sortedRanks[2] == 4 &&
			sortedRanks[3] == 3 && sortedRanks[4] == 2 {
			isStraight = true
			highStraight = 5
		}
	}

	// Count groups by frequency
	counts := make(map[int][]int)
	for rank, count := range rankCount {
		counts[count] = append(counts[count], rank)
	}
	for count := range counts {
		sort.Sort(sort.Reverse(sort.IntSlice(counts[count])))
	}

	// Determine hand category and tiebreakers
	var category int
	var tiebreak []int

	switch {
	case isFlush && isStraight:
		category = StraightFlush
		tiebreak = []int{highStraight}

	case rankCount[14] == 1 && rankCount[5] == 1 && rankCount[4] == 1 && rankCount[3] == 1 && rankCount[2] == 1 && isStraight:
		// This is the wheel straight flush case, already handled above
		category = StraightFlush
		tiebreak = []int{5}

	case len(counts[4]) > 0:
		category = FourOfAKind
		quad := counts[4][0]
		kicker := 0
		for r, c := range rankCount {
			if c == 1 {
				kicker = r
				break
			}
		}
		tiebreak = []int{quad, kicker}

	case len(counts[3]) > 0 && len(counts[2]) > 0:
		category = FullHouse
		trip := counts[3][0]
		dPair := counts[2][0]
		tiebreak = []int{trip, dPair}

	case isFlush:
		category = Flush
		tiebreak = sortedRanks

	case isStraight:
		category = Straight
		tiebreak = []int{highStraight}

	case len(counts[3]) > 0:
		category = ThreeOfAKind
		trip := counts[3][0]
		kickers := []int{}
		for r, c := range rankCount {
			if c == 1 {
				kickers = append(kickers, r)
			}
		}
		sort.Sort(sort.Reverse(sort.IntSlice(kickers)))
		tiebreak = append([]int{trip}, kickers...)

	case len(counts[2]) >= 2:
		category = TwoPair
		high := counts[2][0]
		low := counts[2][1]
		kicker := 0
		for r, c := range rankCount {
			if c == 1 {
				kicker = r
				break
			}
		}
		tiebreak = []int{high, low, kicker}

	case len(counts[2]) == 1:
		category = OnePair
		pair := counts[2][0]
		kickers := []int{}
		for r, c := range rankCount {
			if c == 1 {
				kickers = append(kickers, r)
			}
		}
		sort.Sort(sort.Reverse(sort.IntSlice(kickers)))
		tiebreak = append([]int{pair}, kickers...)

	default:
		category = HighCard
		tiebreak = sortedRanks
	}

	return handScore{category: category, tiebreak: tiebreak, hand: hand}, nil
}
```

> Tokens: 4.8k sent, 1.8k received.  
> Applied edit to poker.go  
```
--- FAIL: TestBestHandValid (0.00s)
    --- FAIL: TestBestHandValid/single_hand_always_wins (0.00s)
        poker_test.go:59: BestHand([4♤ 5♤ 7♡ 8♢ J♧]) returned error: invalid card format: 4♤, want: [4♤ 5♤ 7♡ 8♢ J♧]
    --- FAIL: TestBestHandValid/highest_card_out_of_all_hands_wins (0.00s)
        poker_test.go:59: BestHand([4♢ 5♤ 6♤ 8♢ 3♧ 2♤ 4♧ 7♤ 9♡ 10♡ 3♤ 4♤ 5♢ 6♡ J♡]) returned error: invalid card format: 4♢, want: [3♤ 4♤ 5♢ 6♡ J♡]
    --- FAIL: TestBestHandValid/a_tie_has_multiple_winners (0.00s)
        poker_test.go:59: BestHand([4♢ 5♤ 6♤ 8♢ 3♧ 2♤ 4♧ 7♤ 9♡ 10♡ 3♤ 4♤ 5♢ 6♡ J♡ 3♡ 4♡ 5♧ 6♧ J♢]) returned error: invalid card format: 4♢, want: [3♤ 4♤ 5♢ 6♡ J♡ 3♡ 4♡ 5♧ 6♧ J♢]
    --- FAIL: TestBestHandValid/multiple_hands_with_the_same_high_cards,_tie_compares_next_highest_ranked,_down_to_last_card (0.00s)
        poker_test.go:59: BestHand([3♤ 5♡ 6♤ 8♢ 7♡ 2♤ 5♢ 6♢ 8♧ 7♤]) returned error: invalid card format: 3♤, want: [3♤ 5♡ 6♤ 8♢ 7♡]
    --- FAIL: TestBestHandValid/one_pair_beats_high_card (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 6♧ 8♢ K♡ 2♤ 4♡ 6♤ 4♢ J♡]) returned error: invalid card format: 4♤, want: [2♤ 4♡ 6♤ 4♢ J♡]
    --- FAIL: TestBestHandValid/highest_pair_wins (0.00s)
        poker_test.go:59: BestHand([4♤ 2♡ 6♤ 2♢ J♡ 2♤ 4♡ 6♧ 4♢ J♢]) returned error: invalid card format: 4♤, want: [2♤ 4♡ 6♧ 4♢ J♢]
    --- FAIL: TestBestHandValid/two_pairs_beats_one_pair (0.00s)
        poker_test.go:59: BestHand([2♤ 8♡ 6♤ 8♢ J♡ 4♤ 5♡ 4♧ 8♧ 5♧]) returned error: invalid card format: 2♤, want: [4♤ 5♡ 4♧ 8♧ 5♧]
    --- FAIL: TestBestHandValid/both_hands_have_two_pairs,_highest_ranked_pair_wins (0.00s)
        poker_test.go:59: BestHand([2♤ 8♡ 2♢ 8♢ 3♡ 4♤ 5♡ 4♧ 8♤ 5♢]) returned error: invalid card format: 2♤, want: [2♤ 8♡ 2♢ 8♢ 3♡]
    --- FAIL: TestBestHandValid/both_hands_have_two_pairs,_with_the_same_highest_ranked_pair,_tie_goes_to_low_pair (0.00s)
        poker_test.go:59: BestHand([2♤ Q♤ 2♧ Q♢ J♡ J♢ Q♡ J♤ 8♢ Q♧]) returned error: invalid card format: 2♤, want: [J♢ Q♡ J♤ 8♢ Q♧]
    --- FAIL: TestBestHandValid/both_hands_have_two_identically_ranked_pairs,_tie_goes_to_remaining_card_(kicker) (0.00s)
        poker_test.go:59: BestHand([J♢ Q♡ J♤ 8♢ Q♧ J♤ Q♤ J♧ 2♢ Q♢]) returned error: invalid card format: J♢, want: [J♢ Q♡ J♤ 8♢ Q♧]
    --- FAIL: TestBestHandValid/both_hands_have_two_pairs_that_add_to_the_same_value,_win_goes_to_highest_pair (0.00s)
        poker_test.go:59: BestHand([6♤ 6♡ 3♤ 3♡ A♤ 7♡ 7♤ 2♡ 2♤ A♧]) returned error: invalid card format: 6♤, want: [7♡ 7♤ 2♡ 2♤ A♧]
    --- FAIL: TestBestHandValid/two_pairs_first_ranked_by_largest_pair (0.00s)
        poker_test.go:59: BestHand([5♧ 2♤ 5♤ 4♡ 4♧ 6♤ 2♤ 6♡ 7♧ 2♧]) returned error: invalid card format: 5♧, want: [6♤ 2♤ 6♡ 7♧ 2♧]
    --- FAIL: TestBestHandValid/three_of_a_kind_beats_two_pair (0.00s)
        poker_test.go:59: BestHand([2♤ 8♡ 2♡ 8♢ J♡ 4♤ 5♡ 4♧ 8♤ 4♡]) returned error: invalid card format: 2♤, want: [4♤ 5♡ 4♧ 8♤ 4♡]
    --- FAIL: TestBestHandValid/both_hands_have_three_of_a_kind,_tie_goes_to_highest_ranked_triplet (0.00s)
        poker_test.go:59: BestHand([2♤ 2♡ 2♧ 8♢ J♡ 4♤ A♡ A♤ 8♧ A♢]) returned error: invalid card format: 2♤, want: [4♤ A♡ A♤ 8♧ A♢]
    --- FAIL: TestBestHandValid/with_multiple_decks,_two_players_can_have_same_three_of_a_kind,_ties_go_to_highest_remaining_cards (0.00s)
        poker_test.go:59: BestHand([4♤ A♡ A♤ 7♧ A♢ 4♤ A♡ A♤ 8♧ A♢]) returned error: invalid card format: 4♤, want: [4♤ A♡ A♤ 8♧ A♢]
    --- FAIL: TestBestHandValid/a_straight_beats_three_of_a_kind (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♧ 8♢ 4♡ 3♤ 4♢ 2♤ 6♢ 5♧]) returned error: invalid card format: 4♤, want: [3♤ 4♢ 2♤ 6♢ 5♧]
    --- FAIL: TestBestHandValid/aces_can_end_a_straight_(10_J_Q_K_A) (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♧ 8♢ 4♡ 10♢ J♡ Q♤ K♢ A♧]) returned error: invalid card format: 4♤, want: [10♢ J♡ Q♤ K♢ A♧]
    --- FAIL: TestBestHandValid/aces_can_start_a_straight_(A_2_3_4_5) (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♧ 8♢ 4♡ 4♢ A♡ 3♤ 2♢ 5♧]) returned error: invalid card format: 4♤, want: [4♢ A♡ 3♤ 2♢ 5♧]
    --- FAIL: TestBestHandValid/both_hands_with_a_straight,_tie_goes_to_highest_ranked_card (0.00s)
        poker_test.go:59: BestHand([4♤ 6♧ 7♤ 8♢ 5♡ 5♤ 7♡ 8♤ 9♢ 6♡]) returned error: invalid card format: 4♤, want: [5♤ 7♡ 8♤ 9♢ 6♡]
    --- FAIL: TestBestHandValid/even_though_an_ace_is_usually_high,_a_5-high_straight_is_the_lowest-scoring_straight (0.00s)
        poker_test.go:59: BestHand([2♡ 3♧ 4♢ 5♢ 6♡ 4♤ A♡ 3♤ 2♢ 5♡]) returned error: invalid card format: 2♡, want: [2♡ 3♧ 4♢ 5♢ 6♡]
    --- FAIL: TestBestHandValid/flush_beats_a_straight (0.00s)
        poker_test.go:59: BestHand([4♧ 6♡ 7♢ 8♢ 5♡ 2♤ 4♤ 5♤ 6♤ 7♤]) returned error: invalid card format: 4♧, want: [2♤ 4♤ 5♤ 6♤ 7♤]
    --- FAIL: TestBestHandValid/both_hands_have_a_flush,_tie_goes_to_high_card,_down_to_the_last_one_if_necessary (0.00s)
        poker_test.go:59: BestHand([4♡ 7♡ 8♡ 9♡ 6♡ 2♤ 4♤ 5♤ 6♤ 7♤]) returned error: invalid card format: 4♡, want: [4♡ 7♡ 8♡ 9♡ 6♡]
    --- FAIL: TestBestHandValid/full_house_beats_a_flush (0.00s)
        poker_test.go:59: BestHand([3♡ 6♡ 7♡ 8♡ 5♡ 4♤ 5♡ 4♧ 5♢ 4♡]) returned error: invalid card format: 3♡, want: [4♤ 5♡ 4♧ 5♢ 4♡]
    --- FAIL: TestBestHandValid/both_hands_have_a_full_house,_tie_goes_to_highest-ranked_triplet (0.00s)
        poker_test.go:59: BestHand([4♡ 4♤ 4♢ 9♤ 9♢ 5♡ 5♤ 5♢ 8♤ 8♢]) returned error: invalid card format: 4♡, want: [5♡ 5♤ 5♢ 8♤ 8♢]
    --- FAIL: TestBestHandValid/with_multiple_decks,_both_hands_have_a_full_house_with_the_same_triplet,_tie_goes_to_the_pair (0.00s)
        poker_test.go:59: BestHand([5♡ 5♤ 5♢ 9♤ 9♢ 5♡ 5♤ 5♢ 8♤ 8♢]) returned error: invalid card format: 5♡, want: [5♡ 5♤ 5♢ 9♤ 9♢]
    --- FAIL: TestBestHandValid/four_of_a_kind_beats_a_full_house (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♢ 5♢ 4♡ 3♤ 3♡ 2♤ 3♢ 3♧]) returned error: invalid card format: 4♤, want: [3♤ 3♡ 2♤ 3♢ 3♧]
    --- FAIL: TestBestHandValid/both_hands_have_four_of_a_kind,_tie_goes_to_high_quad (0.00s)
        poker_test.go:59: BestHand([2♤ 2♡ 2♧ 8♢ 2♢ 4♤ 5♡ 5♤ 5♢ 5♧]) returned error: invalid card format: 2♤, want: [4♤ 5♡ 5♤ 5♢ 5♧]
    --- FAIL: TestBestHandValid/with_multiple_decks,_both_hands_with_identical_four_of_a_kind,_tie_determined_by_kicker (0.00s)
        poker_test.go:59: BestHand([3♤ 3♡ 2♤ 3♢ 3♧ 3♤ 3♡ 4♤ 3♢ 3♧]) returned error: invalid card format: 3♤, want: [3♤ 3♡ 4♤ 3♢ 3♧]
    --- FAIL: TestBestHandValid/straight_flush_beats_four_of_a_kind (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 5♤ 5♢ 5♧ 7♤ 8♤ 9♤ 6♤ 10♤]) returned error: invalid card format: 4♤, want: [7♤ 8♤ 9♤ 6♤ 10♤]
    --- FAIL: TestBestHandValid/both_hands_have_straight_flush,_tie_goes_to_highest-ranked_card (0.00s)
        poker_test.go:59: BestHand([4♡ 6♡ 7♡ 8♡ 5♡ 5♤ 7♤ 8♤ 9♤ 6♤]) returned error: invalid card format: 4♡, want: [5♤ 7♤ 8♤ 9♤ 6♤]
FAIL
FAIL	poker	0.002s
FAIL

```