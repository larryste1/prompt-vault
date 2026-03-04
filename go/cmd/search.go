package cmd

import (
	"fmt"
	"strings"

	"prompt-vault/internal/vault"

	"github.com/spf13/cobra"
)

var (
	searchTags  string
	searchTag   string
	searchLimit int
)

var searchCmd = &cobra.Command{
	Use:   "search [query]",
	Short: "Fuzzy search prompts",
	Long:  `Search prompts by keyword or tag with fuzzy matching.`,
	Args:  cobra.MaximumNArgs(1),
	RunE: func(cmd *cobra.Command, args []string) error {
		query := ""
		if len(args) > 0 {
			query = args[0]
		}

		v, err := vault.NewVault("")
		if err != nil {
			return fmt.Errorf("failed to initialize vault: %w", err)
		}

		listResult, err := v.ListAll()
		if err != nil {
			return fmt.Errorf("failed to list prompts: %w", err)
		}

		// Parse tag filters
		var tags []string
		if searchTags != "" {
			for _, t := range strings.Split(searchTags, ",") {
				t = strings.TrimSpace(t)
				if t != "" {
					tags = append(tags, t)
				}
			}
		}
		if searchTag != "" {
			tags = append(tags, searchTag)
		}

		// Search
		results := vault.SearchPrompts(listResult.Prompts, query, tags, searchLimit)

		if len(results) == 0 {
			fmt.Println("No results found")
			return nil
		}

		// Display results
		fmt.Printf("Search Results (%d found)\n\n", len(results))
		fmt.Printf("%-20s %-20s %-6s %s\n", "Name", "Tags", "Score", "Preview")
		fmt.Println(strings.Repeat("-", 70))

		for _, r := range results {
			preview := r.Prompt.Content
			if len(preview) > 40 {
				preview = preview[:40] + "..."
			}
			preview = strings.ReplaceAll(preview, "\n", " ")

			tagsStr := strings.Join(r.Prompt.Tags, ",")
			if len(tagsStr) > 18 {
				tagsStr = tagsStr[:18] + "..."
			}

			fmt.Printf("%-20s %-20s %-6.1f %s\n",
				r.Prompt.Name,
				tagsStr,
				r.Score,
				preview,
			)
		}

		return nil
	},
}

func init() {
	rootCmd.AddCommand(searchCmd)
	searchCmd.Flags().StringVar(&searchTags, "tags", "", "Filter by tags")
	searchCmd.Flags().StringVarP(&searchTag, "tag", "t", "", "Filter by single tag")
	searchCmd.Flags().IntVarP(&searchLimit, "limit", "l", 10, "Max results")
}
