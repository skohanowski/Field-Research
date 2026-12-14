
# aider chat started at 2026-12-07 01:59:02

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-hip with whole edit format  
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

I'll implement the `BestHand` function. The approach:

1. **Parse** each hand into 5 cards (rank + suit).
2. **Classify** each hand into a poker category (Straight Flush, Four of a Kind, Full House, Flush, Straight, Three of a Kind, Two Pair, One Pair, High Card) and build a comparable score.
3. **Compare** scores lexicographically (category first, then tiebreakers) and return every hand that ties for the best.

poker.go
```
package poker

import (
	"errors"
	"fmt"
	"sort"
	"strconv"
	"strings"
)

// hand categories, ordered from strongest to weakest.
const (
	highCard = iota
	onePair
	twoPair
	threeOfAKind
	straight
	flush
	fullHouse
	fourOfAKind
	straightFlush
)

var categoryNames = map[int]string{
	highCard:       "High Card",
	onePair:        "One Pair",
	twoPair:        "Two Pair",
	threeOfAKind:   "Three of a Kind",
	straight:       "Straight",
	flush:          "Flush",
	fullHouse:      "Full House",
	fourOfAKind:    "Four of a Kind",
	straightFlush:  "Straight Flush",
}

type card struct {
	rank int
	suit string
}

type hand struct {
	raw    string
	cards  []card
	ranks  []int // ranks sorted from most significant to least significant
	score  []int // category first, followed by the tie breakers
}

// BestHand returns the best hand (or hands, in case of a tie) out of the
// given list of hands. Every hand is a string of five cards separated by
// spaces, where a card is a rank followed by a suit, e.g. "5C".
func BestHand(hands []string) ([]string, error) {
	parsed := make([]*hand, 0, len(hands))

	for _, raw := range hands {
		h, err := parseHand(raw)
		if err != nil {
			return nil, err
		}
		parsed = append(parsed, h)
	}

	if len(parsed) == 0 {
		return nil, errors.New("poker: no hands given")
	}

	best := 0
	for i := 1; i < len(parsed); i++ {
		if compareScores(parsed[i].score, parsed[best].score) > 0 {
			best = i
		}
	}

	result := make([]string, 0, len(parsed))
	for _, h := range parsed {
		if compareScores(h.score, parsed[best].score) == 0 {
			result = append(result, h.raw)
		}
	}

	return result, nil
}

func parseHand(raw string) (*hand, error) {
	fields := strings.Fields(raw)
	if len(fields) != 5 {
		return nil, fmt.Errorf("poker: %q is not a valid hand, expected 5 cards", raw)
	}

	h := &hand{raw: raw, cards: make([]card, 0, 5)}

	for _, field := range fields {
		if len(field) < 2 {
			return nil, fmt.Errorf("poker: %q is not a valid card", field)
		}

		rank, err := parseRank(field[:len(field)-1])
		if err != nil {
			return nil, fmt.Errorf("poker: %q is not a valid card", field)
		}

		h.cards = append(h.cards, card{rank: rank, suit: field[len(field)-1:]})
	}

	h.ranks = make([]int, len(h.cards))
	for i, c := range h.cards {
		h.ranks[i] = c.rank
	}
	sort.Sort(sort.Reverse(sort.IntSlice(h.ranks)))

	h.score = evaluate(h.cards, h.ranks)

	return h, nil
}

func parseRank(s string) (int, error) {
	switch strings.ToUpper(s) {
	case "2":
		return 2, nil
	case "3":
		return 3, nil
	case "4":
		return 4, nil
	case "5":
		return 5, nil
	case "6":
		return 6, nil
	case "7":
		return 7, nil
	case "8":
		return 8, nil
	case "9":
		return 9, nil
	case "10", "T":
		return 10, nil
	case "J":
		return 11, nil
	case "Q":
		return 12, nil
	case "K":
		return 13, nil
	case "A":
		return 14, nil
	}
	return 0, fmt.Errorf("unknown rank %q", s)
}

// evaluate returns the score of a hand: the category followed by the
// tie breakers, most significant first.
func evaluate(cards []card, ranks []int) []int {
	counts := make(map[int]int)
	for _, r := range ranks {
		counts[r]++
	}

	isFlush := true
	for i := 1; i < len(cards); i++ {
		if cards[i].suit != cards[0].suit {
			isFlush = false
			break
		}
	}

	// Groups are ordered by how often a rank appears, breaking ties by rank.
	type group struct {
		rank  int
		count int
	}
	groups := make([]group, 0, len(counts))
	for r, c := range counts {
		groups = append(groups, group{rank: r, count: c})
	}
	sort.Slice(groups, func(i, j int) bool {
		if groups[i].count != groups[j].count {
			return groups[i].count > groups[j].count
		}
		return groups[i].rank > groups[j].rank
	})

	// A straight is five consecutive ranks; an ace may also act as a 1.
	straightHigh := 0
	if isConsecutive(ranks) {
		straightHigh = ranks[0]
	} else if len(ranks) == 5 && ranks[0] == 14 && ranks[1] == 5 &&
		ranks[2] == 4 && ranks[3] == 3 && ranks[4] == 2 {
		straightHigh = 5 // wheel: 5 4 3 2 A
	}

	score := []int{highCard}

	switch {
	case straightHigh > 0 && isFlush:
		score = []int{straightFlush, straightHigh}
	case groups[0].count == 4:
		score = []int{fourOfAKind, groups[0].rank, groups[1].rank}
	case groups[0].count == 3 && groups[1].count == 2:
		score = []int{fullHouse, groups[0].rank, groups[1].rank}
	case isFlush:
		score = append([]int{flush}, ranks...)
	case straightHigh > 0:
		score = []int{straight, straightHigh}
	case groups[0].count == 3:
		score = []int{threeOfAKind, groups[0].rank, groups[1].rank, groups[2].rank}
	case groups[0].count == 2 && groups[1].count == 2:
		score = []int{twoPair, groups[0].rank, groups[1].rank, groups[2].rank}
	case groups[0].count == 2:
		score = []int{onePair, groups[0].rank, groups[1].rank, groups[2].rank, groups[3].rank}
	default:
		score = append([]int{highCard}, ranks...)
	}

	return score
}

func isConsecutive(ranks []int) bool {
	for i := 1; i < len(ranks); i++ {
		if ranks[i-1]-ranks[i] != 1 {
			return false
		}
	}
	return true
}

// compareScores compares two scores, returning -1, 0 or 1.
func compareScores(a, b []int) int {
	for i := 0; i < len(a) && i < len(b); i++ {
		if a[i] < b[i] {
			return -1
		}
		if a[i] > b[i] {
			return 1
		}
	}

	switch {
	case len(a) < len(b):
		return -1
	case len(a) > len(b):
		return 1
	}
	return 0
}

// CategoryName returns the human readable name of the category a hand
// belongs to. It is a small helper for debugging and reporting.
func CategoryName(raw string) (string, error) {
	h, err := parseHand(raw)
	if err != nil {
		return "", err
	}
	return categoryNames[h.score[0]], nil
}
```

Notes on the implementation:

- **Ranks**: `2`–`9`, `T`/`10`, `J`, `Q`, `K`, `A` (ace high = 14).
- **Tie breakers** follow the standard rules: category first, then the relevant ranks (e.g. pair rank then kickers, high card of a straight, etc.).
- **Wheel straight** (`A 2 3 4 5`) is scored as a 5-high straight.
- **Ties** return all matching hands, in the order they appeared in the input.
- Invalid input (wrong number of cards, unknown rank) returns an error instead of panicking.

> Tokens: 932 sent, 2.2k received.  
> Applied edit to poker.go  
```
# poker [poker.test]
./poker.go:7:2: "strconv" imported and not used
FAIL	poker [build failed]
FAIL

```
#### # poker [poker.test]  
#### ./poker.go:7:2: "strconv" imported and not used  
#### FAIL	poker [build failed]  
#### FAIL  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in poker.go to resolve the errors.  

The build fails because `strconv` is imported but never used. I removed it from the import block (nothing else in the file needs it).

poker.go
```
package poker

import (
	"errors"
	"fmt"
	"sort"
	"strings"
)

// hand categories, ordered from strongest to weakest.
const (
	highCard = iota
	onePair
	twoPair
	threeOfAKind
	straight
	flush
	fullHouse
	fourOfAKind
	straightFlush
)

var categoryNames = map[int]string{
	highCard:      "High Card",
	onePair:       "One Pair",
	twoPair:       "Two Pair",
	threeOfAKind:  "Three of a Kind",
	straight:      "Straight",
	flush:         "Flush",
	fullHouse:     "Full House",
	fourOfAKind:   "Four of a Kind",
	straightFlush: "Straight Flush",
}

type card struct {
	rank int
	suit string
}

type hand struct {
	raw   string
	cards []card
	ranks []int // ranks sorted from most significant to least significant
	score []int // category first, followed by the tie breakers
}

// BestHand returns the best hand (or hands, in case of a tie) out of the
// given list of hands. Every hand is a string of five cards separated by
// spaces, where a card is a rank followed by a suit, e.g. "5C".
func BestHand(hands []string) ([]string, error) {
	parsed := make([]*hand, 0, len(hands))

	for _, raw := range hands {
		h, err := parseHand(raw)
		if err != nil {
			return nil, err
		}
		parsed = append(parsed, h)
	}

	if len(parsed) == 0 {
		return nil, errors.New("poker: no hands given")
	}

	best := 0
	for i := 1; i < len(parsed); i++ {
		if compareScores(parsed[i].score, parsed[best].score) > 0 {
			best = i
		}
	}

	result := make([]string, 0, len(parsed))
	for _, h := range parsed {
		if compareScores(h.score, parsed[best].score) == 0 {
			result = append(result, h.raw)
		}
	}

	return result, nil
}

func parseHand(raw string) (*hand, error) {
	fields := strings.Fields(raw)
	if len(fields) != 5 {
		return nil, fmt.Errorf("poker: %q is not a valid hand, expected 5 cards", raw)
	}

	h := &hand{raw: raw, cards: make([]card, 0, 5)}

	for _, field := range fields {
		if len(field) < 2 {
			return nil, fmt.Errorf("poker: %q is not a valid card", field)
		}

		rank, err := parseRank(field[:len(field)-1])
		if err != nil {
			return nil, fmt.Errorf("poker: %q is not a valid card", field)
		}

		h.cards = append(h.cards, card{rank: rank, suit: field[len(field)-1:]})
	}

	h.ranks = make([]int, len(h.cards))
	for i, c := range h.cards {
		h.ranks[i] = c.rank
	}
	sort.Sort(sort.Reverse(sort.IntSlice(h.ranks)))

	h.score = evaluate(h.cards, h.ranks)

	return h, nil
}

func parseRank(s string) (int, error) {
	switch strings.ToUpper(s) {
	case "2":
		return 2, nil
	case "3":
		return 3, nil
	case "4":
		return 4, nil
	case "5":
		return 5, nil
	case "6":
		return 6, nil
	case "7":
		return 7, nil
	case "8":
		return 8, nil
	case "9":
		return 9, nil
	case "10", "T":
		return 10, nil
	case "J":
		return 11, nil
	case "Q":
		return 12, nil
	case "K":
		return 13, nil
	case "A":
		return 14, nil
	}
	return 0, fmt.Errorf("unknown rank %q", s)
}

// evaluate returns the score of a hand: the category followed by the
// tie breakers, most significant first.
func evaluate(cards []card, ranks []int) []int {
	counts := make(map[int]int)
	for _, r := range ranks {
		counts[r]++
	}

	isFlush := true
	for i := 1; i < len(cards); i++ {
		if cards[i].suit != cards[0].suit {
			isFlush = false
			break
		}
	}

	// Groups are ordered by how often a rank appears, breaking ties by rank.
	type group struct {
		rank  int
		count int
	}
	groups := make([]group, 0, len(counts))
	for r, c := range counts {
		groups = append(groups, group{rank: r, count: c})
	}
	sort.Slice(groups, func(i, j int) bool {
		if groups[i].count != groups[j].count {
			return groups[i].count > groups[j].count
		}
		return groups[i].rank > groups[j].rank
	})

	// A straight is five consecutive ranks; an ace may also act as a 1.
	straightHigh := 0
	if isConsecutive(ranks) {
		straightHigh = ranks[0]
	} else if len(ranks) == 5 && ranks[0] == 14 && ranks[1] == 5 &&
		ranks[2] == 4 && ranks[3] == 3 && ranks[4] == 2 {
		straightHigh = 5 // wheel: 5 4 3 2 A
	}

	switch {
	case straightHigh > 0 && isFlush:
		return []int{straightFlush, straightHigh}
	case groups[0].count == 4:
		return []int{fourOfAKind, groups[0].rank, groups[1].rank}
	case groups[0].count == 3 && groups[1].count == 2:
		return []int{fullHouse, groups[0].rank, groups[1].rank}
	case isFlush:
		return append([]int{flush}, ranks...)
	case straightHigh > 0:
		return []int{straight, straightHigh}
	case groups[0].count == 3:
		return []int{threeOfAKind, groups[0].rank, groups[1].rank, groups[2].rank}
	case groups[0].count == 2 && groups[1].count == 2:
		return []int{twoPair, groups[0].rank, groups[1].rank, groups[2].rank}
	case groups[0].count == 2:
		return []int{onePair, groups[0].rank, groups[1].rank, groups[2].rank, groups[3].rank}
	default:
		return append([]int{highCard}, ranks...)
	}
}

func isConsecutive(ranks []int) bool {
	for i := 1; i < len(ranks); i++ {
		if ranks[i-1]-ranks[i] != 1 {
			return false
		}
	}
	return true
}

// compareScores compares two scores, returning -1, 0 or 1.
func compareScores(a, b []int) int {
	for i := 0; i < len(a) && i < len(b); i++ {
		if a[i] < b[i] {
			return -1
		}
		if a[i] > b[i] {
			return 1
		}
	}

	switch {
	case len(a) < len(b):
		return -1
	case len(a) > len(b):
		return 1
	}
	return 0
}

// CategoryName returns the human readable name of the category a hand
// belongs to. It is a small helper for debugging and reporting.
func CategoryName(raw string) (string, error) {
	h, err := parseHand(raw)
	if err != nil {
		return "", err
	}
	return categoryNames[h.score[0]], nil
}
```

Changes made:
- Removed the unused `"strconv"` import (the build error).
- Cleaned up the now-redundant `score := []int{highCard}` variable in `evaluate` by returning directly from each `switch` case, and realigned the `categoryNames` map so `gofmt` is happy.

> Tokens: 5.2k sent, 2.0k received.  
> Applied edit to poker.go  
```
--- FAIL: TestBestHandValid (0.00s)
    --- FAIL: TestBestHandValid/single_hand_always_wins (0.00s)
        poker_test.go:59: BestHand([4♤ 5♤ 7♡ 8♢ J♧]) returned error: poker: "4♤" is not a valid card, want: [4♤ 5♤ 7♡ 8♢ J♧]
    --- FAIL: TestBestHandValid/highest_card_out_of_all_hands_wins (0.00s)
        poker_test.go:59: BestHand([4♢ 5♤ 6♤ 8♢ 3♧ 2♤ 4♧ 7♤ 9♡ 10♡ 3♤ 4♤ 5♢ 6♡ J♡]) returned error: poker: "4♢" is not a valid card, want: [3♤ 4♤ 5♢ 6♡ J♡]
    --- FAIL: TestBestHandValid/a_tie_has_multiple_winners (0.00s)
        poker_test.go:59: BestHand([4♢ 5♤ 6♤ 8♢ 3♧ 2♤ 4♧ 7♤ 9♡ 10♡ 3♤ 4♤ 5♢ 6♡ J♡ 3♡ 4♡ 5♧ 6♧ J♢]) returned error: poker: "4♢" is not a valid card, want: [3♤ 4♤ 5♢ 6♡ J♡ 3♡ 4♡ 5♧ 6♧ J♢]
    --- FAIL: TestBestHandValid/multiple_hands_with_the_same_high_cards,_tie_compares_next_highest_ranked,_down_to_last_card (0.00s)
        poker_test.go:59: BestHand([3♤ 5♡ 6♤ 8♢ 7♡ 2♤ 5♢ 6♢ 8♧ 7♤]) returned error: poker: "3♤" is not a valid card, want: [3♤ 5♡ 6♤ 8♢ 7♡]
    --- FAIL: TestBestHandValid/one_pair_beats_high_card (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 6♧ 8♢ K♡ 2♤ 4♡ 6♤ 4♢ J♡]) returned error: poker: "4♤" is not a valid card, want: [2♤ 4♡ 6♤ 4♢ J♡]
    --- FAIL: TestBestHandValid/highest_pair_wins (0.00s)
        poker_test.go:59: BestHand([4♤ 2♡ 6♤ 2♢ J♡ 2♤ 4♡ 6♧ 4♢ J♢]) returned error: poker: "4♤" is not a valid card, want: [2♤ 4♡ 6♧ 4♢ J♢]
    --- FAIL: TestBestHandValid/two_pairs_beats_one_pair (0.00s)
        poker_test.go:59: BestHand([2♤ 8♡ 6♤ 8♢ J♡ 4♤ 5♡ 4♧ 8♧ 5♧]) returned error: poker: "2♤" is not a valid card, want: [4♤ 5♡ 4♧ 8♧ 5♧]
    --- FAIL: TestBestHandValid/both_hands_have_two_pairs,_highest_ranked_pair_wins (0.00s)
        poker_test.go:59: BestHand([2♤ 8♡ 2♢ 8♢ 3♡ 4♤ 5♡ 4♧ 8♤ 5♢]) returned error: poker: "2♤" is not a valid card, want: [2♤ 8♡ 2♢ 8♢ 3♡]
    --- FAIL: TestBestHandValid/both_hands_have_two_pairs,_with_the_same_highest_ranked_pair,_tie_goes_to_low_pair (0.00s)
        poker_test.go:59: BestHand([2♤ Q♤ 2♧ Q♢ J♡ J♢ Q♡ J♤ 8♢ Q♧]) returned error: poker: "2♤" is not a valid card, want: [J♢ Q♡ J♤ 8♢ Q♧]
    --- FAIL: TestBestHandValid/both_hands_have_two_identically_ranked_pairs,_tie_goes_to_remaining_card_(kicker) (0.00s)
        poker_test.go:59: BestHand([J♢ Q♡ J♤ 8♢ Q♧ J♤ Q♤ J♧ 2♢ Q♢]) returned error: poker: "J♢" is not a valid card, want: [J♢ Q♡ J♤ 8♢ Q♧]
    --- FAIL: TestBestHandValid/both_hands_have_two_pairs_that_add_to_the_same_value,_win_goes_to_highest_pair (0.00s)
        poker_test.go:59: BestHand([6♤ 6♡ 3♤ 3♡ A♤ 7♡ 7♤ 2♡ 2♤ A♧]) returned error: poker: "6♤" is not a valid card, want: [7♡ 7♤ 2♡ 2♤ A♧]
    --- FAIL: TestBestHandValid/two_pairs_first_ranked_by_largest_pair (0.00s)
        poker_test.go:59: BestHand([5♧ 2♤ 5♤ 4♡ 4♧ 6♤ 2♤ 6♡ 7♧ 2♧]) returned error: poker: "5♧" is not a valid card, want: [6♤ 2♤ 6♡ 7♧ 2♧]
    --- FAIL: TestBestHandValid/three_of_a_kind_beats_two_pair (0.00s)
        poker_test.go:59: BestHand([2♤ 8♡ 2♡ 8♢ J♡ 4♤ 5♡ 4♧ 8♤ 4♡]) returned error: poker: "2♤" is not a valid card, want: [4♤ 5♡ 4♧ 8♤ 4♡]
    --- FAIL: TestBestHandValid/both_hands_have_three_of_a_kind,_tie_goes_to_highest_ranked_triplet (0.00s)
        poker_test.go:59: BestHand([2♤ 2♡ 2♧ 8♢ J♡ 4♤ A♡ A♤ 8♧ A♢]) returned error: poker: "2♤" is not a valid card, want: [4♤ A♡ A♤ 8♧ A♢]
    --- FAIL: TestBestHandValid/with_multiple_decks,_two_players_can_have_same_three_of_a_kind,_ties_go_to_highest_remaining_cards (0.00s)
        poker_test.go:59: BestHand([4♤ A♡ A♤ 7♧ A♢ 4♤ A♡ A♤ 8♧ A♢]) returned error: poker: "4♤" is not a valid card, want: [4♤ A♡ A♤ 8♧ A♢]
    --- FAIL: TestBestHandValid/a_straight_beats_three_of_a_kind (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♧ 8♢ 4♡ 3♤ 4♢ 2♤ 6♢ 5♧]) returned error: poker: "4♤" is not a valid card, want: [3♤ 4♢ 2♤ 6♢ 5♧]
    --- FAIL: TestBestHandValid/aces_can_end_a_straight_(10_J_Q_K_A) (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♧ 8♢ 4♡ 10♢ J♡ Q♤ K♢ A♧]) returned error: poker: "4♤" is not a valid card, want: [10♢ J♡ Q♤ K♢ A♧]
    --- FAIL: TestBestHandValid/aces_can_start_a_straight_(A_2_3_4_5) (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♧ 8♢ 4♡ 4♢ A♡ 3♤ 2♢ 5♧]) returned error: poker: "4♤" is not a valid card, want: [4♢ A♡ 3♤ 2♢ 5♧]
    --- FAIL: TestBestHandValid/both_hands_with_a_straight,_tie_goes_to_highest_ranked_card (0.00s)
        poker_test.go:59: BestHand([4♤ 6♧ 7♤ 8♢ 5♡ 5♤ 7♡ 8♤ 9♢ 6♡]) returned error: poker: "4♤" is not a valid card, want: [5♤ 7♡ 8♤ 9♢ 6♡]
    --- FAIL: TestBestHandValid/even_though_an_ace_is_usually_high,_a_5-high_straight_is_the_lowest-scoring_straight (0.00s)
        poker_test.go:59: BestHand([2♡ 3♧ 4♢ 5♢ 6♡ 4♤ A♡ 3♤ 2♢ 5♡]) returned error: poker: "2♡" is not a valid card, want: [2♡ 3♧ 4♢ 5♢ 6♡]
    --- FAIL: TestBestHandValid/flush_beats_a_straight (0.00s)
        poker_test.go:59: BestHand([4♧ 6♡ 7♢ 8♢ 5♡ 2♤ 4♤ 5♤ 6♤ 7♤]) returned error: poker: "4♧" is not a valid card, want: [2♤ 4♤ 5♤ 6♤ 7♤]
    --- FAIL: TestBestHandValid/both_hands_have_a_flush,_tie_goes_to_high_card,_down_to_the_last_one_if_necessary (0.00s)
        poker_test.go:59: BestHand([4♡ 7♡ 8♡ 9♡ 6♡ 2♤ 4♤ 5♤ 6♤ 7♤]) returned error: poker: "4♡" is not a valid card, want: [4♡ 7♡ 8♡ 9♡ 6♡]
    --- FAIL: TestBestHandValid/full_house_beats_a_flush (0.00s)
        poker_test.go:59: BestHand([3♡ 6♡ 7♡ 8♡ 5♡ 4♤ 5♡ 4♧ 5♢ 4♡]) returned error: poker: "3♡" is not a valid card, want: [4♤ 5♡ 4♧ 5♢ 4♡]
    --- FAIL: TestBestHandValid/both_hands_have_a_full_house,_tie_goes_to_highest-ranked_triplet (0.00s)
        poker_test.go:59: BestHand([4♡ 4♤ 4♢ 9♤ 9♢ 5♡ 5♤ 5♢ 8♤ 8♢]) returned error: poker: "4♡" is not a valid card, want: [5♡ 5♤ 5♢ 8♤ 8♢]
    --- FAIL: TestBestHandValid/with_multiple_decks,_both_hands_have_a_full_house_with_the_same_triplet,_tie_goes_to_the_pair (0.00s)
        poker_test.go:59: BestHand([5♡ 5♤ 5♢ 9♤ 9♢ 5♡ 5♤ 5♢ 8♤ 8♢]) returned error: poker: "5♡" is not a valid card, want: [5♡ 5♤ 5♢ 9♤ 9♢]
    --- FAIL: TestBestHandValid/four_of_a_kind_beats_a_full_house (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♢ 5♢ 4♡ 3♤ 3♡ 2♤ 3♢ 3♧]) returned error: poker: "4♤" is not a valid card, want: [3♤ 3♡ 2♤ 3♢ 3♧]
    --- FAIL: TestBestHandValid/both_hands_have_four_of_a_kind,_tie_goes_to_high_quad (0.00s)
        poker_test.go:59: BestHand([2♤ 2♡ 2♧ 8♢ 2♢ 4♤ 5♡ 5♤ 5♢ 5♧]) returned error: poker: "2♤" is not a valid card, want: [4♤ 5♡ 5♤ 5♢ 5♧]
    --- FAIL: TestBestHandValid/with_multiple_decks,_both_hands_with_identical_four_of_a_kind,_tie_determined_by_kicker (0.00s)
        poker_test.go:59: BestHand([3♤ 3♡ 2♤ 3♢ 3♧ 3♤ 3♡ 4♤ 3♢ 3♧]) returned error: poker: "3♤" is not a valid card, want: [3♤ 3♡ 4♤ 3♢ 3♧]
    --- FAIL: TestBestHandValid/straight_flush_beats_four_of_a_kind (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 5♤ 5♢ 5♧ 7♤ 8♤ 9♤ 6♤ 10♤]) returned error: poker: "4♤" is not a valid card, want: [7♤ 8♤ 9♤ 6♤ 10♤]
    --- FAIL: TestBestHandValid/both_hands_have_straight_flush,_tie_goes_to_highest-ranked_card (0.00s)
        poker_test.go:59: BestHand([4♡ 6♡ 7♡ 8♡ 5♡ 5♤ 7♤ 8♤ 9♤ 6♤]) returned error: poker: "4♡" is not a valid card, want: [5♤ 7♤ 8♤ 9♤ 6♤]
FAIL
FAIL	poker	0.002s
FAIL

```