package cmd

import (
	"fmt"
	"os"

	"github.com/spf13/cobra"
)

var (
	version = "0.1.0"
	rootCmd = &cobra.Command{
		Use:   "vault",
		Short: "Prompt Vault - Save, tag, search, and version your best prompts",
		Long: `Prompt Vault is a CLI tool to manage your AI prompts.

Features:
  - Save prompts with tags
  - Fuzzy search by keyword or tag
  - Copy to clipboard with one command
  - Version history with git
  - Export/Import for backup
  - Interactive TUI when run without arguments`,
		Version: version,
		Run: func(cmd *cobra.Command, args []string) {
			// No arguments = run TUI
			InteractiveMode()
		},
	}
)

func Execute() {
	if err := rootCmd.Execute(); err != nil {
		fmt.Println(err)
		os.Exit(1)
	}
}

func init() {
	// Global flags can be added here
	rootCmd.PersistentFlags().String("data-dir", "", "Data directory (default: ~/.prompt_vault)")
}
