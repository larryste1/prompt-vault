package cmd

import (
	"bufio"
	"fmt"
	"os"
	"strings"

	"prompt-vault/internal/vault"

	"github.com/spf13/cobra"
)

var (
	createName    string
	createTags    string
	createFile    string
	createMessage string
)

var createCmd = &cobra.Command{
	Use:   "create",
	Short: "Create a new prompt",
	Long:  `Create a new prompt entry with a name, content, and optional tags.`,
	RunE: func(cmd *cobra.Command, args []string) error {
		if createName == "" {
			return fmt.Errorf("--name is required")
		}

		// Get content
		var content string
		var err error

		if createFile != "" {
			content, err = readFile(createFile)
			if err != nil {
				return fmt.Errorf("failed to read file: %w", err)
			}
		} else {
			// Check if stdin has data
			stat, _ := os.Stdin.Stat()
			if (stat.Mode() & os.ModeCharDevice) == 0 {
				reader := bufio.NewReader(os.Stdin)
				content, _ = reader.ReadString('\xff')
			} else {
				// Interactive mode
				fmt.Print("Enter prompt content (or press Enter for empty): ")
				reader := bufio.NewReader(os.Stdin)
				content, _ = reader.ReadString('\n')
				content = strings.TrimSpace(content)
			}
		}

		// Parse tags
		var tags []string
		if createTags != "" {
			for _, t := range strings.Split(createTags, ",") {
				t = strings.TrimSpace(t)
				if t != "" {
					tags = append(tags, t)
				}
			}
		}

		// Create vault and save
		v, err := vault.NewVault("")
		if err != nil {
			return fmt.Errorf("failed to initialize vault: %w", err)
		}

		result, err := v.Create(createName, content, tags, createMessage)
		if err != nil {
			return fmt.Errorf("failed to create prompt: %w", err)
		}

		if result.Success {
			fmt.Printf("✓ Created prompt '%s' with %d tags\n", createName, len(tags))
			if len(tags) > 0 {
				fmt.Printf("  Tags: %s\n", strings.Join(tags, ", "))
			}
		} else {
			return fmt.Errorf("%s", result.Error)
		}

		return nil
	},
}

func init() {
	rootCmd.AddCommand(createCmd)
	createCmd.Flags().StringVarP(&createName, "name", "n", "", "Name for the prompt")
	createCmd.Flags().StringVarP(&createTags, "tags", "t", "", "Comma-separated tags")
	createCmd.Flags().StringVarP(&createFile, "file", "f", "", "Read prompt from file")
	createCmd.Flags().StringVarP(&createMessage, "message", "m", "Initial version", "Version message")
}

func readFile(path string) (string, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return "", err
	}
	return string(data), nil
}
