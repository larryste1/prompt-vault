package cmd

import (
	"fmt"
	"os"
	"strings"

	"prompt-vault/internal/vault"

	"github.com/spf13/cobra"
	"gopkg.in/yaml.v3"
)

var importMerge bool

var importCmd = &cobra.Command{
	Use:   "import [file]",
	Short: "Import prompts",
	Long:  `Import prompts from a backup file.`,
	Args:  cobra.ExactArgs(1),
	RunE: func(cmd *cobra.Command, args []string) error {
		file := args[0]

		if _, err := os.Stat(file); os.IsNotExist(err) {
			return fmt.Errorf("file not found: %s", file)
		}

		data, err := os.ReadFile(file)
		if err != nil {
			return fmt.Errorf("failed to read file: %w", err)
		}

		var result vault.ListResult
		if strings.HasSuffix(file, ".json") {
			// JSON parsing would need proper struct tags
			return fmt.Errorf("JSON import not yet supported")
		} else {
			if err := yaml.Unmarshal(data, &result); err != nil {
				return fmt.Errorf("failed to parse YAML: %w", err)
			}
		}

		v, err := vault.NewVault("")
		if err != nil {
			return fmt.Errorf("failed to initialize vault: %w", err)
		}

		imported := 0
		skipped := 0

		for _, p := range result.Prompts {
			createResult, err := v.Create(p.Name, p.Content, p.Tags, fmt.Sprintf("Imported from %s", file))
			if err != nil {
				skipped++
				continue
			}
			if createResult.Success {
				imported++
			} else {
				if importMerge {
					skipped++
				} else {
					skipped++
				}
			}
		}

		fmt.Printf("✓ Imported %d prompts (%d skipped)\n", imported, skipped)
		return nil
	},
}

func init() {
	rootCmd.AddCommand(importCmd)
	importCmd.Flags().BoolVarP(&importMerge, "merge", "m", false, "Don't overwrite existing")
}
