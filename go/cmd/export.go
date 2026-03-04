package cmd

import (
	"encoding/json"
	"fmt"
	"os"
	"strings"

	"prompt-vault/internal/vault"

	"github.com/spf13/cobra"
	"gopkg.in/yaml.v3"
)

var (
	exportOutput string
	exportFormat string
)

var exportCmd = &cobra.Command{
	Use:   "export",
	Short: "Export vault",
	Long:  `Export all prompts to a file.`,
	RunE: func(cmd *cobra.Command, args []string) error {
		v, err := vault.NewVault("")
		if err != nil {
			return fmt.Errorf("failed to initialize vault: %w", err)
		}

		result, err := v.ListAll()
		if err != nil {
			return fmt.Errorf("failed to list prompts: %w", err)
		}

		var data []byte
		output := exportOutput

		if strings.ToLower(exportFormat) == "json" {
			if !strings.HasSuffix(output, ".json") {
				output = strings.Replace(output, ".yaml", ".json", 1)
			}
			data, err = json.MarshalIndent(result, "", "  ")
		} else {
			data, err = yaml.Marshal(&result)
		}

		if err != nil {
			return fmt.Errorf("failed to marshal data: %w", err)
		}

		if err := os.WriteFile(output, data, 0644); err != nil {
			return fmt.Errorf("failed to write file: %w", err)
		}

		fmt.Printf("✓ Exported %d prompts to %s\n", len(result.Prompts), output)
		return nil
	},
}

func init() {
	rootCmd.AddCommand(exportCmd)
	exportCmd.Flags().StringVarP(&exportOutput, "output", "o", "vault_export.yaml", "Output file")
	exportCmd.Flags().StringVarP(&exportFormat, "format", "", "yaml", "Format: yaml or json")
}
