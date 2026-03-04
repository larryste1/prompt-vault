package cmd

import (
	"fmt"

	"prompt-vault/internal/vault"

	"github.com/spf13/cobra"
)

var deleteConfirm bool

var deleteCmd = &cobra.Command{
	Use:   "delete [name]",
	Short: "Delete a prompt",
	Long:  `Delete a prompt from the vault.`,
	Args:  cobra.ExactArgs(1),
	RunE: func(cmd *cobra.Command, args []string) error {
		name := args[0]

		if !deleteConfirm {
			fmt.Printf("Delete prompt '%s'? (y/N): ", name)
			var response string
			fmt.Scanln(&response)
			if response != "y" && response != "Y" {
				fmt.Println("Cancelled")
				return nil
			}
		}

		v, err := vault.NewVault("")
		if err != nil {
			return fmt.Errorf("failed to initialize vault: %w", err)
		}

		result, err := v.Delete(name)
		if err != nil {
			return fmt.Errorf("failed to delete: %w", err)
		}

		if !result.Success {
			return fmt.Errorf("%s", result.Error)
		}

		fmt.Printf("✓ Deleted prompt '%s'\n", name)
		return nil
	},
}

func init() {
	rootCmd.AddCommand(deleteCmd)
	deleteCmd.Flags().BoolVarP(&deleteConfirm, "confirm", "y", false, "Skip confirmation")
}
