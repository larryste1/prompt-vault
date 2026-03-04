package cmd

import (
	"fmt"
	"sort"
	"strings"

	"prompt-vault/internal/vault"

	"github.com/spf13/cobra"
)

var tagsCount bool

var tagsCmd = &cobra.Command{
	Use:   "tags",
	Short: "List all tags",
	Long:  `List all tags used in the vault.`,
	RunE: func(cmd *cobra.Command, args []string) error {
		v, err := vault.NewVault("")
		if err != nil {
			return fmt.Errorf("failed to initialize vault: %w", err)
		}

		result, err := v.ListAll()
		if err != nil {
			return fmt.Errorf("failed to list prompts: %w", err)
		}

		// Count tags
		tagCounts := make(map[string]int)
		for _, p := range result.Prompts {
			for _, tag := range p.Tags {
				tagCounts[tag]++
			}
		}

		if len(tagCounts) == 0 {
			fmt.Println("No tags found")
			return nil
		}

		// Sort by count
		type tagCount struct {
			Tag   string
			Count int
		}
		var tags []tagCount
		for tag, count := range tagCounts {
			tags = append(tags, tagCount{tag, count})
		}
		sort.Slice(tags, func(i, j int) bool {
			return tags[i].Count > tags[j].Count
		})

		// Display
		fmt.Println("Tags")
		fmt.Println(strings.Repeat("-", 30))

		if tagsCount {
			for _, tc := range tags {
				fmt.Printf("%-20s %d\n", tc.Tag, tc.Count)
			}
		} else {
			for _, tc := range tags {
				fmt.Println(tc.Tag)
			}
		}

		return nil
	},
}

func init() {
	rootCmd.AddCommand(tagsCmd)
	tagsCmd.Flags().BoolVar(&tagsCount, "count", false, "Show usage count")
}
