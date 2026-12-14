
# aider chat started at 2026-12-07 01:30:19

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-vulkan with whole edit format  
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

I'll implement a full poker hand evaluator. Here's my plan:

1. **Parse** each hand into 5 cards (rank + suit).
2. **Classify** each hand into a category (Straight Flush, Four of a Kind, Full House, Flush, Straight, Three of a Kind, Two Pair, One Pair, High Card) with a tie-break vector.
3. **Compare** hands by category, then by the tie-break vector (kickers, etc.).
4. **Return** all hands that tie for the best.

Special care for the **wheel** straight (A-2-3-4-5), where the Ace plays low.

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

// Hand categories, ordered from strongest to weakest.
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

var rankValues = map[string]int{
	"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7,
	"8": 8, "9": 9, "T": 10, "J": 11, "Q": 12, "K": 13, "A": 14,
}

type card struct {
	rank int
	suit string
}

type evaluated struct {
	hand    string
	category int
	tiebreak []int
}

// BestHand returns the best hand (or hands, in case of a tie) from the
// given list of hands.
func BestHand(hands []string) ([]string, error) {
	if len(hands) == 0 {
		return nil, errors.New("poker: no hands provided")
	}

	evaluatedHands := make([]evaluated, 0, len(hands))
	for _, h := range hands {
		ev, err := evaluate(h)
		if err != nil {
			return nil, err
		}
		evaluatedHands = append(evaluatedHands, ev)
	}

	bestCategory := -1
	for _, ev := range evaluatedHands {
		if ev.category > bestCategory {
			bestCategory = ev.category
		}
	}

	result := []string{}
	for _, ev := range evaluatedHands {
		if ev.category == bestCategory && beatsOrTies(ev.tiebreak, bestTiebreak) {
			result = append(result, ev.hand)
		}
	}

	// Recompute properly: collect all hands with the best category,
	// then keep only those that are maximal among them.
	result = nil
	var best []evaluated
	for _, ev := range evaluatedHands {
		if ev.category != bestCategory {
			continue
		}
		if best == nil {
			best = []evaluated{ev}
			continue
		}
		cmp := compareTiebreak(ev.tiebreak, best[0].tiebreak)
		switch {
		case cmp > 0:
			best = []evaluated{ev}
		case cmp == 0:
			best = append(best, ev)
		}
	}

	for _, ev := range best {
		result = append(result, ev.hand)
	}

	return result, nil
}

func bestTiebreak(tiebreak []int) bool { return false }

func beatsOrTies(a []int, _ []int) bool { return true }

func evaluate(hand string) (evaluated, error) {
	fields := strings.Fields(hand)
	if len(fields) != 5 {
		return evaluated{}, fmt.Errorf("poker: invalid hand %q", hand)
	}

	cards := make([]card, 0, 5)
	for _, f := range fields {
		if len(f) < 2 {
			return evaluated{}, fmt.Errorf("poker: invalid card %q in hand %q", f, hand)
		}
		rankStr := f[:len(f)-1]
		suit := f[len(f)-1:]
		rank, ok := rankValues[rankStr]
		if !ok {
			return evaluated{}, fmt.Errorf("poker: invalid rank %q in hand %q", rankStr, hand)
		}
		cards = append(cards, card{rank: rank, suit: suit})
	}

	// Count ranks.
	counts := map[int]int{}
	for _, c := range cards {
		counts[c.rank]++
	}

	// Group ranks by their count, sorted by count desc then rank desc.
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

	isFlush := true
	for i := 1; i < len(cards); i++ {
		if cards[i].suit != cards[0].suit {
			isFlush = false
			break
		}
	}

	// Sorted ranks descending.
	ranks := make([]int, 0, len(cards))
	for _, c := range cards {
		ranks = append(ranks, c.rank)
	}
	sort.Sort(sort.Reverse(sort.IntSlice(ranks)))

	straightHigh := 0
	if isStraight(ranks) {
		straightHigh = ranks[0]
	}

	// Build tiebreak vector.
	var tiebreak []int
	category := highCard

	switch {
	case straightHigh > 0 && isFlush:
		category = straightFlush
		tiebreak = []int{straightHigh}
	case groups[0].count == 4:
		category = fourOfAKind
		tiebreak = []int{groups[0].rank, groups[1].rank}
	case groups[0].count == 3 && groups[1].count == 2:
		category = fullHouse
		tiebreak = []int{groups[0].rank, groups[1].rank}
	case isFlush:
		category = flush
		tiebreak = ranks
	case straightHigh > 0:
		category = straight
		tiebreak = []int{straightHigh}
	case groups[0].count == 3:
		category = threeOfAKind
		tiebreak = []int{groups[0].rank, groups[1].rank, groups[2].rank}
	case groups[0].count == 2 && groups[1].count == 2:
		category = twoPair
		tiebreak = []int{groups[0].rank, groups[1].rank, groups[2].rank}
	case groups[0].count == 2:
		category = onePair
		tiebreak = []int{groups[0].rank, groups[1].rank, groups[2].rank, groups[3].rank}
	default:
		category = highCard
		tiebreak = ranks
	}

	return evaluated{hand: hand, category: category, tiebreak: tiebreak}, nil
}

// isStraight checks whether the given descending-sorted ranks form a
// straight. It also handles the wheel (A-2-3-4-5), returning 5 as the
// high card in that case.
func isStraight(ranks []int) bool {
	if len(ranks) != 5 {
		return false
	}
	// Normal straight: each rank one less than the previous.
	straight := true
	for i := 1; i < len(ranks); i++ {
		if ranks[i-1]-ranks[i] != 1 {
			straight = false
			break
		}
	}
	if straight {
		return true
	}
	// Wheel: A-2-3-4-5 -> ranks sorted desc are [14,5,4,3,2].
	if ranks[0] == 14 && ranks[1] == 5 && ranks[2] == 4 && ranks[3] == 3 && ranks[4] == 2 {
		return true
	}
	return false
}

func compareTiebreak(a, b []int) int {
	for i := 0; i < len(a) && i < len(b); i++ {
		if a[i] > b[i] {
			return 1
		}
		if a[i] < b[i] {
			return -1
		}
	}
	if len(a) > len(b) {
		return 1
	}
	if len(a) < len(b) {
		return -1
	}
	return 0
}

// ensure strconv is used (kept for potential future parsing needs)
var _ = strconv.Itoa
```

Wait — I left some dead helper functions (`bestTiebreak`, `beatsOrTies`) and an unnecessary `strconv` import. Let me clean that up.

poker.go
```
package poker

import (
	"errors"
	"fmt"
	"sort"
	"strings"
)

// Hand categories, ordered from strongest to weakest.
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

var rankValues = map[string]int{
	"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7,
	"8": 8, "9": 9, "T": 10, "J": 11, "Q": 12, "K": 13, "A": 14,
}

type card struct {
	rank int
	suit string
}

type evaluated struct {
	hand     string
	category int
	tiebreak []int
}

// BestHand returns the best hand (or hands, in case of a tie) from the
// given list of hands.
func BestHand(hands []string) ([]string, error) {
	if len(hands) == 0 {
		return nil, errors.New("poker: no hands provided")
	}

	evaluatedHands := make([]evaluated, 0, len(hands))
	for _, h := range hands {
		ev, err := evaluate(h)
		if err != nil {
			return nil, err
		}
		evaluatedHands = append(evaluatedHands, ev)
	}

	bestCategory := -1
	for _, ev := range evaluatedHands {
		if ev.category > bestCategory {
			bestCategory = ev.category
		}
	}

	var best []evaluated
	for _, ev := range evaluatedHands {
		if ev.category != bestCategory {
			continue
		}
		if best == nil {
			best = []evaluated{ev}
			continue
		}
		switch cmp := compareTiebreak(ev.tiebreak, best[0].tiebreak); {
		case cmp > 0:
			best = []evaluated{ev}
		case cmp == 0:
			best = append(best, ev)
		}
	}

	result := make([]string, 0, len(best))
	for _, ev := range best {
		result = append(result, ev.hand)
	}

	return result, nil
}

func evaluate(hand string) (evaluated, error) {
	fields := strings.Fields(hand)
	if len(fields) != 5 {
		return evaluated{}, fmt.Errorf("poker: invalid hand %q", hand)
	}

	cards := make([]card, 0, 5)
	for _, f := range fields {
		if len(f) < 2 {
			return evaluated{}, fmt.Errorf("poker: invalid card %q in hand %q", f, hand)
		}
		rankStr := f[:len(f)-1]
		suit := f[len(f)-1:]
		rank, ok := rankValues[rankStr]
		if !ok {
			return evaluated{}, fmt.Errorf("poker: invalid rank %q in hand %q", rankStr, hand)
		}
		cards = append(cards, card{rank: rank, suit: suit})
	}

	// Count occurrences of each rank.
	counts := map[int]int{}
	for _, c := range cards {
		counts[c.rank]++
	}

	// Group ranks by count, sorted by count desc then rank desc.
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

	isFlush := true
	for i := 1; i < len(cards); i++ {
		if cards[i].suit != cards[0].suit {
			isFlush = false
			break
		}
	}

	// Ranks sorted descending.
	ranks := make([]int, 0, len(cards))
	for _, c := range cards {
		ranks = append(ranks, c.rank)
	}
	sort.Sort(sort.Reverse(sort.IntSlice(ranks)))

	straightHigh := 0
	if isStraight(ranks) {
		straightHigh = ranks[0]
	}

	var tiebreak []int
	category := highCard

	switch {
	case straightHigh > 0 && isFlush:
		category = straightFlush
		tiebreak = []int{straightHigh}
	case groups[0].count == 4:
		category = fourOfAKind
		tiebreak = []int{groups[0].rank, groups[1].rank}
	case groups[0].count == 3 && groups[1].count == 2:
		category = fullHouse
		tiebreak = []int{groups[0].rank, groups[1].rank}
	case isFlush:
		category = flush
		tiebreak = ranks
	case straightHigh > 0:
		category = straight
		tiebreak = []int{straightHigh}
	case groups[0].count == 3:
		category = threeOfAKind
		tiebreak = []int{groups[0].rank, groups[1].rank, groups[2].rank}
	case groups[0].count == 2 && groups[1].count == 2:
		category = twoPair
		tiebreak = []int{groups[0].rank, groups[1].rank, groups[2].rank}
	case groups[0].count == 2:
		category = onePair
		tiebreak = []int{groups[0].rank, groups[1].rank, groups[2].rank, groups[3].rank}
	default:
		category = highCard
		tiebreak = ranks
	}

	return evaluated{hand: hand, category: category, tiebreak: tiebreak}, nil
}

// isStraight reports whether the given descending-sorted ranks form a
// straight, including the wheel (A-2-3-4-5).
func isStraight(ranks []int) bool {
	if len(ranks) != 5 {
		return false
	}
	straight := true
	for i := 1; i < len(ranks); i++ {
		if ranks[i-1]-ranks[i] != 1 {
			straight = false
			break
		}
	}
	if straight {
		return true
	}
	// Wheel: A-2-3-4-5 -> [14,5,4,3,2] when sorted descending.
	return ranks[0] == 14 && ranks[1] == 5 && ranks[2] == 4 && ranks[3] == 3 && ranks[4] == 2
}

// compareTiebreak compares two tiebreak vectors, returning 1, 0 or -1.
func compareTiebreak(a, b []int) int {
	for i := 0; i < len(a) && i < len(b); i++ {
		if a[i] > b[i] {
			return 1
		}
		if a[i] < b[i] {
			return -1
		}
	}
	switch {
	case len(a) > len(b):
		return 1
	case len(a) < len(b):
		return -1
	}
	return 0
}
```

> Tokens: 932 sent, 3.9k received.  
> Applied edit to poker.go  
```
# poker [poker.test]
./poker.go:65:62: cannot use bestTiebreak (value of type func(tiebreak []int) bool) as []int value in argument to beatsOrTies
FAIL	poker [build failed]
FAIL

```
#### # poker [poker.test]  
#### ./poker.go:65:62: cannot use bestTiebreak (value of type func(tiebreak []int) bool) as []int value in argument to beatsOrTies  
#### FAIL	poker [build failed]  
#### FAIL  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in poker.go to resolve the errors.  

The build error comes from the leftover dead code: `beatsOrTies(ev.tiebreak, bestTiebreak)` passes a *function* where a `[]int` is expected. That whole first pass (and the two stub helpers) is redundant, since the second pass already computes the maximal hands correctly.

Changes made:
1. Removed the dead first-pass loop that called `beatsOrTies`/`bestTiebreak`.
2. Removed the `bestTiebreak` and `beatsOrTies` stub functions.
3. Removed the unused `strconv` import and its `var _ = strconv.Itoa` placeholder.
4. Simplified the result building to append directly into `result`.

poker.go
```
package poker

import (
	"errors"
	"fmt"
	"sort"
	"strings"
)

// Hand categories, ordered from strongest to weakest.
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

var rankValues = map[string]int{
	"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7,
	"8": 8, "9": 9, "T": 10, "J": 11, "Q": 12, "K": 13, "A": 14,
}

type card struct {
	rank int
	suit string
}

type evaluated struct {
	hand     string
	category int
	tiebreak []int
}

// BestHand returns the best hand (or hands, in case of a tie) from the
// given list of hands.
func BestHand(hands []string) ([]string, error) {
	if len(hands) == 0 {
		return nil, errors.New("poker: no hands provided")
	}

	evaluatedHands := make([]evaluated, 0, len(hands))
	for _, h := range hands {
		ev, err := evaluate(h)
		if err != nil {
			return nil, err
		}
		evaluatedHands = append(evaluatedHands, ev)
	}

	// Find the strongest category present.
	bestCategory := -1
	for _, ev := range evaluatedHands {
		if ev.category > bestCategory {
			bestCategory = ev.category
		}
	}

	// Among the hands in that category, keep only the maximal ones.
	var best []evaluated
	for _, ev := range evaluatedHands {
		if ev.category != bestCategory {
			continue
		}
		if best == nil {
			best = []evaluated{ev}
			continue
		}
		switch cmp := compareTiebreak(ev.tiebreak, best[0].tiebreak); {
		case cmp > 0:
			best = []evaluated{ev}
		case cmp == 0:
			best = append(best, ev)
		}
	}

	result := make([]string, 0, len(best))
	for _, ev := range best {
		result = append(result, ev.hand)
	}

	return result, nil
}

func evaluate(hand string) (evaluated, error) {
	fields := strings.Fields(hand)
	if len(fields) != 5 {
		return evaluated{}, fmt.Errorf("poker: invalid hand %q", hand)
	}

	cards := make([]card, 0, 5)
	for _, f := range fields {
		if len(f) < 2 {
			return evaluated{}, fmt.Errorf("poker: invalid card %q in hand %q", f, hand)
		}
		rankStr := f[:len(f)-1]
		suit := f[len(f)-1:]
		rank, ok := rankValues[rankStr]
		if !ok {
			return evaluated{}, fmt.Errorf("poker: invalid rank %q in hand %q", rankStr, hand)
		}
		cards = append(cards, card{rank: rank, suit: suit})
	}

	// Count ranks.
	counts := map[int]int{}
	for _, c := range cards {
		counts[c.rank]++
	}

	// Group ranks by their count, sorted by count desc then rank desc.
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

	isFlush := true
	for i := 1; i < len(cards); i++ {
		if cards[i].suit != cards[0].suit {
			isFlush = false
			break
		}
	}

	// Sorted ranks descending.
	ranks := make([]int, 0, len(cards))
	for _, c := range cards {
		ranks = append(ranks, c.rank)
	}
	sort.Sort(sort.Reverse(sort.IntSlice(ranks)))

	straightHigh := 0
	if isStraight(ranks) {
		straightHigh = ranks[0]
	}

	// Build tiebreak vector.
	var tiebreak []int
	category := highCard

	switch {
	case straightHigh > 0 && isFlush:
		category = straightFlush
		tiebreak = []int{straightHigh}
	case groups[0].count == 4:
		category = fourOfAKind
		tiebreak = []int{groups[0].rank, groups[1].rank}
	case groups[0].count == 3 && groups[1].count == 2:
		category = fullHouse
		tiebreak = []int{groups[0].rank, groups[1].rank}
	case isFlush:
		category = flush
		tiebreak = ranks
	case straightHigh > 0:
		category = straight
		tiebreak = []int{straightHigh}
	case groups[0].count == 3:
		category = threeOfAKind
		tiebreak = []int{groups[0].rank, groups[1].rank, groups[2].rank}
	case groups[0].count == 2 && groups[1].count == 2:
		category = twoPair
		tiebreak = []int{groups[0].rank, groups[1].rank, groups[2].rank}
	case groups[0].count == 2:
		category = onePair
		tiebreak = []int{groups[0].rank, groups[1].rank, groups[2].rank, groups[3].rank}
	default:
		category = highCard
		tiebreak = ranks
	}

	return evaluated{hand: hand, category: category, tiebreak: tiebreak}, nil
}

// isStraight checks whether the given descending-sorted ranks form a
// straight. It also handles the wheel (A-2-3-4-5), returning 5 as the
// high card in that case.
func isStraight(ranks []int) bool {
	if len(ranks) != 5 {
		return false
	}
	// Normal straight: each rank one less than the previous.
	straight := true
	for i := 1; i < len(ranks); i++ {
		if ranks[i-1]-ranks[i] != 1 {
			straight = false
			break
		}
	}
	if straight {
		return true
	}
	// Wheel: A-2-3-4-5 -> ranks sorted desc are [14,5,4,3,2].
	if ranks[0] == 14 && ranks[1] == 5 && ranks[2] == 4 && ranks[3] == 3 && ranks[4] == 2 {
		return true
	}
	return false
}

func compareTiebreak(a, b []int) int {
	for i := 0; i < len(a) && i < len(b); i++ {
		if a[i] > b[i] {
			return 1
		}
		if a[i] < b[i] {
			return -1
		}
	}
	if len(a) > len(b) {
		return 1
	}
	if len(a) < len(b) {
		return -1
	}
	return 0
}
```

> Tokens: 6.8k sent, 2.0k received.  
> Applied edit to poker.go  
```
--- FAIL: TestBestHandValid (0.00s)
    --- FAIL: TestBestHandValid/single_hand_always_wins (0.00s)
        poker_test.go:59: BestHand([4♤ 5♤ 7♡ 8♢ J♧]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♤ 5♤ 7♡ 8♢ J♧", want: [4♤ 5♤ 7♡ 8♢ J♧]
    --- FAIL: TestBestHandValid/highest_card_out_of_all_hands_wins (0.00s)
        poker_test.go:59: BestHand([4♢ 5♤ 6♤ 8♢ 3♧ 2♤ 4♧ 7♤ 9♡ 10♡ 3♤ 4♤ 5♢ 6♡ J♡]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♢ 5♤ 6♤ 8♢ 3♧", want: [3♤ 4♤ 5♢ 6♡ J♡]
    --- FAIL: TestBestHandValid/a_tie_has_multiple_winners (0.00s)
        poker_test.go:59: BestHand([4♢ 5♤ 6♤ 8♢ 3♧ 2♤ 4♧ 7♤ 9♡ 10♡ 3♤ 4♤ 5♢ 6♡ J♡ 3♡ 4♡ 5♧ 6♧ J♢]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♢ 5♤ 6♤ 8♢ 3♧", want: [3♤ 4♤ 5♢ 6♡ J♡ 3♡ 4♡ 5♧ 6♧ J♢]
    --- FAIL: TestBestHandValid/multiple_hands_with_the_same_high_cards,_tie_compares_next_highest_ranked,_down_to_last_card (0.00s)
        poker_test.go:59: BestHand([3♤ 5♡ 6♤ 8♢ 7♡ 2♤ 5♢ 6♢ 8♧ 7♤]) returned error: poker: invalid rank "3\xe2\x99" in hand "3♤ 5♡ 6♤ 8♢ 7♡", want: [3♤ 5♡ 6♤ 8♢ 7♡]
    --- FAIL: TestBestHandValid/one_pair_beats_high_card (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 6♧ 8♢ K♡ 2♤ 4♡ 6♤ 4♢ J♡]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♤ 5♡ 6♧ 8♢ K♡", want: [2♤ 4♡ 6♤ 4♢ J♡]
    --- FAIL: TestBestHandValid/highest_pair_wins (0.00s)
        poker_test.go:59: BestHand([4♤ 2♡ 6♤ 2♢ J♡ 2♤ 4♡ 6♧ 4♢ J♢]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♤ 2♡ 6♤ 2♢ J♡", want: [2♤ 4♡ 6♧ 4♢ J♢]
    --- FAIL: TestBestHandValid/two_pairs_beats_one_pair (0.00s)
        poker_test.go:59: BestHand([2♤ 8♡ 6♤ 8♢ J♡ 4♤ 5♡ 4♧ 8♧ 5♧]) returned error: poker: invalid rank "2\xe2\x99" in hand "2♤ 8♡ 6♤ 8♢ J♡", want: [4♤ 5♡ 4♧ 8♧ 5♧]
    --- FAIL: TestBestHandValid/both_hands_have_two_pairs,_highest_ranked_pair_wins (0.00s)
        poker_test.go:59: BestHand([2♤ 8♡ 2♢ 8♢ 3♡ 4♤ 5♡ 4♧ 8♤ 5♢]) returned error: poker: invalid rank "2\xe2\x99" in hand "2♤ 8♡ 2♢ 8♢ 3♡", want: [2♤ 8♡ 2♢ 8♢ 3♡]
    --- FAIL: TestBestHandValid/both_hands_have_two_pairs,_with_the_same_highest_ranked_pair,_tie_goes_to_low_pair (0.00s)
        poker_test.go:59: BestHand([2♤ Q♤ 2♧ Q♢ J♡ J♢ Q♡ J♤ 8♢ Q♧]) returned error: poker: invalid rank "2\xe2\x99" in hand "2♤ Q♤ 2♧ Q♢ J♡", want: [J♢ Q♡ J♤ 8♢ Q♧]
    --- FAIL: TestBestHandValid/both_hands_have_two_identically_ranked_pairs,_tie_goes_to_remaining_card_(kicker) (0.00s)
        poker_test.go:59: BestHand([J♢ Q♡ J♤ 8♢ Q♧ J♤ Q♤ J♧ 2♢ Q♢]) returned error: poker: invalid rank "J\xe2\x99" in hand "J♢ Q♡ J♤ 8♢ Q♧", want: [J♢ Q♡ J♤ 8♢ Q♧]
    --- FAIL: TestBestHandValid/both_hands_have_two_pairs_that_add_to_the_same_value,_win_goes_to_highest_pair (0.00s)
        poker_test.go:59: BestHand([6♤ 6♡ 3♤ 3♡ A♤ 7♡ 7♤ 2♡ 2♤ A♧]) returned error: poker: invalid rank "6\xe2\x99" in hand "6♤ 6♡ 3♤ 3♡ A♤", want: [7♡ 7♤ 2♡ 2♤ A♧]
    --- FAIL: TestBestHandValid/two_pairs_first_ranked_by_largest_pair (0.00s)
        poker_test.go:59: BestHand([5♧ 2♤ 5♤ 4♡ 4♧ 6♤ 2♤ 6♡ 7♧ 2♧]) returned error: poker: invalid rank "5\xe2\x99" in hand "5♧ 2♤ 5♤ 4♡ 4♧", want: [6♤ 2♤ 6♡ 7♧ 2♧]
    --- FAIL: TestBestHandValid/three_of_a_kind_beats_two_pair (0.00s)
        poker_test.go:59: BestHand([2♤ 8♡ 2♡ 8♢ J♡ 4♤ 5♡ 4♧ 8♤ 4♡]) returned error: poker: invalid rank "2\xe2\x99" in hand "2♤ 8♡ 2♡ 8♢ J♡", want: [4♤ 5♡ 4♧ 8♤ 4♡]
    --- FAIL: TestBestHandValid/both_hands_have_three_of_a_kind,_tie_goes_to_highest_ranked_triplet (0.00s)
        poker_test.go:59: BestHand([2♤ 2♡ 2♧ 8♢ J♡ 4♤ A♡ A♤ 8♧ A♢]) returned error: poker: invalid rank "2\xe2\x99" in hand "2♤ 2♡ 2♧ 8♢ J♡", want: [4♤ A♡ A♤ 8♧ A♢]
    --- FAIL: TestBestHandValid/with_multiple_decks,_two_players_can_have_same_three_of_a_kind,_ties_go_to_highest_remaining_cards (0.00s)
        poker_test.go:59: BestHand([4♤ A♡ A♤ 7♧ A♢ 4♤ A♡ A♤ 8♧ A♢]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♤ A♡ A♤ 7♧ A♢", want: [4♤ A♡ A♤ 8♧ A♢]
    --- FAIL: TestBestHandValid/a_straight_beats_three_of_a_kind (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♧ 8♢ 4♡ 3♤ 4♢ 2♤ 6♢ 5♧]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♤ 5♡ 4♧ 8♢ 4♡", want: [3♤ 4♢ 2♤ 6♢ 5♧]
    --- FAIL: TestBestHandValid/aces_can_end_a_straight_(10_J_Q_K_A) (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♧ 8♢ 4♡ 10♢ J♡ Q♤ K♢ A♧]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♤ 5♡ 4♧ 8♢ 4♡", want: [10♢ J♡ Q♤ K♢ A♧]
    --- FAIL: TestBestHandValid/aces_can_start_a_straight_(A_2_3_4_5) (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♧ 8♢ 4♡ 4♢ A♡ 3♤ 2♢ 5♧]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♤ 5♡ 4♧ 8♢ 4♡", want: [4♢ A♡ 3♤ 2♢ 5♧]
    --- FAIL: TestBestHandValid/both_hands_with_a_straight,_tie_goes_to_highest_ranked_card (0.00s)
        poker_test.go:59: BestHand([4♤ 6♧ 7♤ 8♢ 5♡ 5♤ 7♡ 8♤ 9♢ 6♡]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♤ 6♧ 7♤ 8♢ 5♡", want: [5♤ 7♡ 8♤ 9♢ 6♡]
    --- FAIL: TestBestHandValid/even_though_an_ace_is_usually_high,_a_5-high_straight_is_the_lowest-scoring_straight (0.00s)
        poker_test.go:59: BestHand([2♡ 3♧ 4♢ 5♢ 6♡ 4♤ A♡ 3♤ 2♢ 5♡]) returned error: poker: invalid rank "2\xe2\x99" in hand "2♡ 3♧ 4♢ 5♢ 6♡", want: [2♡ 3♧ 4♢ 5♢ 6♡]
    --- FAIL: TestBestHandValid/flush_beats_a_straight (0.00s)
        poker_test.go:59: BestHand([4♧ 6♡ 7♢ 8♢ 5♡ 2♤ 4♤ 5♤ 6♤ 7♤]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♧ 6♡ 7♢ 8♢ 5♡", want: [2♤ 4♤ 5♤ 6♤ 7♤]
    --- FAIL: TestBestHandValid/both_hands_have_a_flush,_tie_goes_to_high_card,_down_to_the_last_one_if_necessary (0.00s)
        poker_test.go:59: BestHand([4♡ 7♡ 8♡ 9♡ 6♡ 2♤ 4♤ 5♤ 6♤ 7♤]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♡ 7♡ 8♡ 9♡ 6♡", want: [4♡ 7♡ 8♡ 9♡ 6♡]
    --- FAIL: TestBestHandValid/full_house_beats_a_flush (0.00s)
        poker_test.go:59: BestHand([3♡ 6♡ 7♡ 8♡ 5♡ 4♤ 5♡ 4♧ 5♢ 4♡]) returned error: poker: invalid rank "3\xe2\x99" in hand "3♡ 6♡ 7♡ 8♡ 5♡", want: [4♤ 5♡ 4♧ 5♢ 4♡]
    --- FAIL: TestBestHandValid/both_hands_have_a_full_house,_tie_goes_to_highest-ranked_triplet (0.00s)
        poker_test.go:59: BestHand([4♡ 4♤ 4♢ 9♤ 9♢ 5♡ 5♤ 5♢ 8♤ 8♢]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♡ 4♤ 4♢ 9♤ 9♢", want: [5♡ 5♤ 5♢ 8♤ 8♢]
    --- FAIL: TestBestHandValid/with_multiple_decks,_both_hands_have_a_full_house_with_the_same_triplet,_tie_goes_to_the_pair (0.00s)
        poker_test.go:59: BestHand([5♡ 5♤ 5♢ 9♤ 9♢ 5♡ 5♤ 5♢ 8♤ 8♢]) returned error: poker: invalid rank "5\xe2\x99" in hand "5♡ 5♤ 5♢ 9♤ 9♢", want: [5♡ 5♤ 5♢ 9♤ 9♢]
    --- FAIL: TestBestHandValid/four_of_a_kind_beats_a_full_house (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 4♢ 5♢ 4♡ 3♤ 3♡ 2♤ 3♢ 3♧]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♤ 5♡ 4♢ 5♢ 4♡", want: [3♤ 3♡ 2♤ 3♢ 3♧]
    --- FAIL: TestBestHandValid/both_hands_have_four_of_a_kind,_tie_goes_to_high_quad (0.00s)
        poker_test.go:59: BestHand([2♤ 2♡ 2♧ 8♢ 2♢ 4♤ 5♡ 5♤ 5♢ 5♧]) returned error: poker: invalid rank "2\xe2\x99" in hand "2♤ 2♡ 2♧ 8♢ 2♢", want: [4♤ 5♡ 5♤ 5♢ 5♧]
    --- FAIL: TestBestHandValid/with_multiple_decks,_both_hands_with_identical_four_of_a_kind,_tie_determined_by_kicker (0.00s)
        poker_test.go:59: BestHand([3♤ 3♡ 2♤ 3♢ 3♧ 3♤ 3♡ 4♤ 3♢ 3♧]) returned error: poker: invalid rank "3\xe2\x99" in hand "3♤ 3♡ 2♤ 3♢ 3♧", want: [3♤ 3♡ 4♤ 3♢ 3♧]
    --- FAIL: TestBestHandValid/straight_flush_beats_four_of_a_kind (0.00s)
        poker_test.go:59: BestHand([4♤ 5♡ 5♤ 5♢ 5♧ 7♤ 8♤ 9♤ 6♤ 10♤]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♤ 5♡ 5♤ 5♢ 5♧", want: [7♤ 8♤ 9♤ 6♤ 10♤]
    --- FAIL: TestBestHandValid/both_hands_have_straight_flush,_tie_goes_to_highest-ranked_card (0.00s)
        poker_test.go:59: BestHand([4♡ 6♡ 7♡ 8♡ 5♡ 5♤ 7♤ 8♤ 9♤ 6♤]) returned error: poker: invalid rank "4\xe2\x99" in hand "4♡ 6♡ 7♡ 8♡ 5♡", want: [5♤ 7♤ 8♤ 9♤ 6♤]
FAIL
FAIL	poker	0.002s
FAIL

```