// Erali Khurramov 251ADB042
// Resources used: Google Gemini AI "https://share.gemini.google/ZPijRMepVIsV"

package main

import (
	"fmt"
	"math"
	"strconv"
	"strings"
	"sync"
)

// Fill in your details: plain ASCII, no spaces (for example "Anna", "Berzina", "221RDB123").
const (
	StudentName    = "Erali"
	StudentSurname = "Khurramov"
	StudentID      = "251ADB042"
)

// Do not import "sort" or "slices" in this file. Sorting of chunks is done by
// SortChunk (in given.go); merging is your own code.

// ChunkCount returns how many chunks n numbers are split into:
// ceil(sqrt(n)), but never fewer than 4.
// AI (Google Gemini): Prompt "How do I calculate ceil(sqrt(n)) in Go?"
// Link: [https://share.gemini.google/ZPijRMepVIsV]
// Used the math.Sqrt and math.Ceil approach.                         (grade 4)
func ChunkCount(n int) int {
	// TODO
	if n <= 0 {
		return 4
	}
	count := int(math.Ceil(math.Sqrt(float64(n))))

	if count < 4 {
		return 4
	}

	return count
}

// SplitChunks splits nums into exactly k chunks, keeping the original order.
// Chunk sizes differ by at most 1, and the larger chunks come first.
// AI Google Gemini): Prompt "How can I split a slice into k balanced chunks in Go?"
// Link: [https://share.gemini.google/ZPijRMepVIsV]
// Used the base and remainder distribution approach.(grade 5)
func SplitChunks(nums []int, k int) [][]int {
	if k < 1 {
		return nil
	}

	chunks := make([][]int, k)

	base := len(nums) / k
	remainder := len(nums) % k

	start := 0

	for i := 0; i < k; i++ {
		size := base

		if i < remainder {
			size++
		}

		end := start + size

		chunks[i] = append([]int{}, nums[start:end]...)

		start = end
	}

	return chunks
}

// MergeTwo merges two sorted slices into one new sorted slice.
// AI (Google Gemini): Prompt "How do I merge two sorted slices in Go using two indexes?"
// Link: [https://share.gemini.google/ZPijRMepVIsV]
// Used the two-index comparison approach.        (grade 6)
func MergeTwo(a, b []int) []int {
	result := make([]int, 0, len(a)+len(b))

	i, j := 0, 0

	for i < len(a) && j < len(b) {
		if a[i] <= b[j] {
			result = append(result, a[i])
			i++
		} else {
			result = append(result, b[j])
			j++
		}
	}

	result = append(result, a[i:]...)
	result = append(result, b[j:]...)

	return result
}

// MergeAll merges any number of sorted chunks into one sorted slice.
// AI (Google Gemini): Prompt " how can I merge multiple sorted slices using a two-slice merge function in Go?"
// Link: [https://share.gemini.google/ZPijRMepVIsV]
// Used the repeated MergeTwo approach.        (grade 7)
func MergeAll(chunks [][]int) []int {
	result := []int{}

	for _, chunk := range chunks {
		result = MergeTwo(result, chunk)
	}

	return result
}

// SortChunks calls sortFn on every chunk, each in its own goroutine,
// and returns only after all of them have finished.
// AI (Google Gemini): Prompt "How do I run one goroutine per chunk and wait for all goroutines with sync.WaitGroup in Go?"
// Link: [https://share.gemini.google/ZPijRMepVIsV]
// I used the WaitGroup pattern to wait for each chunk's sorting goroutine.              (grade 8)
func SortChunks(chunks [][]int, sortFn func([]int)) {
	var wg sync.WaitGroup

	wg.Add(len(chunks))

	for _, chunk := range chunks {
		go func(c []int) {
			defer wg.Done()
			sortFn(c)
		}(chunk)
	}

	wg.Wait()
}

// ConcurrentSort returns a new sorted slice with the numbers from nums,
// using ChunkCount, SplitChunks, SortChunks (with SortChunk) and MergeAll.
// nums itself must not change.
// AI (Google Gemini): Prompt "How do I combine chunk splitting, concurrent sorting and merging in Go while preserving the original slice?"
// Link: [https://share.gemini.google/ZPijRMepVIsV]
// Used the existing functions to build the complete sorting process.                                        (grade 9)
func ConcurrentSort(nums []int) []int {
	input := append([]int(nil), nums...)

	k := ChunkCount(len(input))
	chunks := SplitChunks(input, k)

	SortChunks(chunks, SortChunk)

	return MergeAll(chunks)
}

// ParseNumbers reads one integer per line from text. Blank lines are
// skipped. An invalid line returns an error that names its line number.
// AI (Google Gemini): Prompt "How do I parse integers from multiline text in Go and report the first invalid line number?"
// Link: [https://share.gemini.google/ZPijRMepVIsV]
// Used strings.TrimSpace, strconv.Atoi and fmt.Errorf for parsing and error handling.(grade 10)
func ParseNumbers(text string) ([]int, error) {
	lines := strings.Split(text, "\n")
	numbers := []int{}

	for i, line := range lines {
		line = strings.TrimSpace(line)

		if line == "" {
			continue
		}

		number, err := strconv.Atoi(line)

		if err != nil {
			return nil, fmt.Errorf("line %d: invalid integer %q", i+1, line)
		}

		numbers = append(numbers, number)
	}

	return numbers, nil
}
