package cmd

import (
	"fmt"
	"strings"

	"prompt-vault/internal/vault"

	"github.com/spf13/cobra"
)

var (
	versionDiff    int
	versionRevert  int
)

var versionCmd = &cobra.Command{
	Use:   "version [name]",
	Short: "View version history",
	Long:  `View version history, diff, or revert to a previous version.`,
	Args:  cobra.ExactArgs(1),
	RunE: func(cmd *cobra.Command, args []string) error {
		name := args[0]

		vm, err := vault.NewVersionManager("")
		if err != nil {
			return fmt.Errorf("failed to initialize version manager: %w", err)
		}

		if versionRevert > 0 {
			result, err := vm.Revert(name, versionRevert)
			if err != nil {
				return fmt.Errorf("failed to revert: %w", err)
			}
			if !result.Success {
				return fmt.Errorf("%s", result.Error)
			}
			fmt.Printf("✓ Reverted '%s' to version %d\n", name, versionRevert)
			return nil
		}

		history := vm.GetHistory(name)
		if len(history) == 0 {
			return fmt.Errorf("no version history for '%s'", name)
		}

		// Display history
		fmt.Printf("Version History: %s\n\n", name)
		fmt.Printf("%-8s %-30s %s\n", "Version", "Message", "Timestamp")
		fmt.Println(strings.Repeat("-", 70))

		for i := len(history) - 1; i >= 0; i-- {
			v := history[i]
			message := v.Message
			if len(message) > 28 {
				message = message[:28] + "..."
			}
			timestamp := v.Timestamp
			if len(timestamp) > 19 {
				timestamp = timestamp[:19]
			}
			fmt.Printf("%-8d %-30s %s\n", v.Version, message, timestamp)
		}

		if versionDiff > 0 && len(history) >= versionDiff {
			fmt.Println("\nDiff from previous version:")
			current := history[len(history)-1]
			target := history[versionDiff-1]
			diff := vm.Diff(current.Content, target.Content)
			fmt.Println(diff)
		}

		return nil
	},
}

func init() {
	rootCmd.AddCommand(versionCmd)
	versionCmd.Flags().IntVarP(&versionDiff, "diff", "d", 0, "Show diff with version")
	versionCmd.Flags().IntVarP(&versionRevert, "revert", "r", 0, "Revert to version")
}
