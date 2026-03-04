package cmd

import (
	"fmt"

	"prompt-vault/internal/vault"

	"github.com/atotto/clipboard"
	"github.com/spf13/cobra"
)

var (
	getNoCopy  bool
	getVerbose bool
	getVersion int
)

var getCmd = &cobra.Command{
	Use:   "get [name]",
	Short: "Get prompt content",
	Long:  `Get prompt content by name and copy to clipboard.`,
	Args:  cobra.ExactArgs(1),
	RunE: func(cmd *cobra.Command, args []string) error {
		name := args[0]

		v, err := vault.NewVault("")
		if err != nil {
			return fmt.Errorf("failed to initialize vault: %w", err)
		}

		var result vault.GetResult
		if getVersion > 0 {
			result, err = v.GetVersion(name, getVersion)
		} else {
			result, err = v.Get(name)
		}

		if err != nil {
			return fmt.Errorf("failed to get prompt: %w", err)
		}

		if !result.Success {
			return fmt.Errorf("%s", result.Error)
		}

		// Display
		if getVerbose {
			fmt.Printf("Name: %s\n", result.Prompt.Name)
			fmt.Printf("Version: %d\n", result.Prompt.Version)
			fmt.Printf("Tags: %s\n", result.Prompt.Tags)
			fmt.Printf("Created: %s\n", result.Prompt.CreatedAt)
			fmt.Printf("Updated: %s\n", result.Prompt.UpdatedAt)
			fmt.Println("---")
			fmt.Println(result.Prompt.Content)
		} else {
			fmt.Println(result.Prompt.Content)
		}

		// Copy to clipboard
		if !getNoCopy {
			if err := clipboard.WriteAll(result.Prompt.Content); err != nil {
				fmt.Printf("⚠ Could not copy to clipboard: %v\n", err)
			} else {
				fmt.Println("\n✓ Copied to clipboard!")
			}
		}

		return nil
	},
}

func init() {
	rootCmd.AddCommand(getCmd)
	getCmd.Flags().BoolVar(&getNoCopy, "no-copy", false, "Don't copy to clipboard")
	getCmd.Flags().BoolVarP(&getVerbose, "verbose", "v", false, "Show metadata")
	getCmd.Flags().IntVar(&getVersion, "version", 0, "Get specific version")
}
