package cmd

import (
	"fmt"
	"strings"

	"prompt-vault/internal/vault"

	"github.com/spf13/cobra"
)

var (
	listTags  bool
	listLimit int
)

var listCmd = &cobra.Command{
	Use:   "list",
	Short: "List all prompts",
	Long:  `List all prompts in the vault.`,
	RunE: func(cmd *cobra.Command, args []string) error {
		v, err := vault.NewVault("")
		if err != nil {
			return fmt.Errorf("failed to initialize vault: %w", err)
		}

		result, err := v.ListAll()
		if err != nil {
			return fmt.Errorf("failed to list prompts: %w", err)
		}

		if len(result.Prompts) == 0 {
			fmt.Println("No prompts in vault")
			return nil
		}

		// Display
		fmt.Printf("Prompt Vault (%d prompts)\n\n", len(result.Prompts))

		if listTags {
			fmt.Printf("%-25s %-25s %-8s %s\n", "Name", "Tags", "Version", "Updated")
			fmt.Println(strings.Repeat("-", 80))
			for i, p := range result.Prompts {
				if i >= listLimit {
					break
				}
				tagsStr := strings.Join(p.Tags, ",")
				if len(tagsStr) > 23 {
					tagsStr = tagsStr[:23] + "..."
				}
				updated := p.UpdatedAt
				if len(updated) > 10 {
					updated = updated[:10]
				}
				fmt.Printf("%-25s %-25s %-8d %s\n", p.Name, tagsStr, p.Version, updated)
			}
		} else {
			fmt.Printf("%-25s %-8s %s\n", "Name", "Version", "Updated")
			fmt.Println(strings.Repeat("-", 50))
			for i, p := range result.Prompts {
				if i >= listLimit {
					break
				}
				updated := p.UpdatedAt
				if len(updated) > 10 {
					updated = updated[:10]
				}
				fmt.Printf("%-25s %-8d %s\n", p.Name, p.Version, updated)
			}
		}

		return nil
	},
}

func init() {
	rootCmd.AddCommand(listCmd)
	listCmd.Flags().BoolVar(&listTags, "tags", false, "Show tags column")
	listCmd.Flags().IntVarP(&listLimit, "limit", "l", 50, "Max results")
}
