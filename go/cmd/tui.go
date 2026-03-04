package cmd

import (
	"bufio"
	"fmt"
	"os"
	"os/exec"
	"strings"

	"prompt-vault/internal/vault"

	"github.com/atotto/clipboard"
)

// runTUI runs the interactive terminal UI
func runTUI() {
	v, err := vault.NewVault("")
	if err != nil {
		fmt.Printf("Error initializing vault: %v\n", err)
		return
	}

	reader := bufio.NewReader(os.Stdin)

	for {
		clearScreen()
		showHeader()
		showMenu()

		fmt.Print("Select option: ")
		choice, _ := reader.ReadString('\n')
		choice = strings.TrimSpace(choice)

		switch choice {
		case "q", "Q":
			fmt.Println("\nGoodbye!")
			return
		case "1":
			listPrompts(v)
			pause()
		case "2":
			createPromptTUI(v, reader)
			pause()
		case "3":
			searchPromptsTUI(v, reader)
			pause()
		case "4":
			viewTags(v)
			pause()
		case "5":
			getPromptTUI(v, reader)
			pause()
		case "6":
			deletePromptTUI(v, reader)
			pause()
		default:
			fmt.Println("Invalid option")
			pause()
		}
	}
}

func clearScreen() {
	cmd := exec.Command("clear")
	cmd.Stdout = os.Stdout
	cmd.Run()
}

func showHeader() {
	fmt.Println("╔══════════════════════════════════════════╗")
	fmt.Println("║         Prompt Vault                     ║")
	fmt.Println("║  Save, tag, search, version prompts      ║")
	fmt.Println("╚══════════════════════════════════════════╝")
	fmt.Println()
}

func showMenu() {
	fmt.Println("Main Menu:")
	fmt.Println("  1 - List all prompts")
	fmt.Println("  2 - Create new prompt")
	fmt.Println("  3 - Search prompts")
	fmt.Println("  4 - View tags")
	fmt.Println("  5 - Get prompt (copy to clipboard)")
	fmt.Println("  6 - Delete prompt")
	fmt.Println("  q - Quit")
	fmt.Println()
}

func listPrompts(v *vault.Vault) {
	result, err := v.ListAll()
	if err != nil {
		fmt.Printf("Error: %v\n", err)
		return
	}

	if len(result.Prompts) == 0 {
		fmt.Println("No prompts in vault")
		return
	}

	fmt.Printf("Prompt Vault (%d prompts)\n\n", len(result.Prompts))
	fmt.Printf("%-3s %-20s %-20s %-8s %s\n", "#", "Name", "Tags", "Version", "Preview")
	fmt.Println(strings.Repeat("-", 80))

	for i, p := range result.Prompts {
		if i >= 20 {
			break
		}
		tagsStr := strings.Join(p.Tags, ", ")
		if tagsStr == "" {
			tagsStr = "-"
		}
		preview := p.Content
		if len(preview) > 40 {
			preview = preview[:40] + "..."
		}
		preview = strings.ReplaceAll(preview, "\n", " ")

		fmt.Printf("%-3d %-20s %-20s %-8d %s\n", i+1, p.Name, tagsStr, p.Version, preview)
	}

	if len(result.Prompts) > 20 {
		fmt.Printf("... and %d more\n", len(result.Prompts)-20)
	}
}

func createPromptTUI(v *vault.Vault, reader *bufio.Reader) {
	fmt.Println("\nCreate New Prompt\n")

	fmt.Print("Prompt name: ")
	name, _ := reader.ReadString('\n')
	name = strings.TrimSpace(name)
	if name == "" {
		fmt.Println("Cancelled")
		return
	}

	fmt.Print("Tags (comma-separated): ")
	tagsInput, _ := reader.ReadString('\n')
	tagsInput = strings.TrimSpace(tagsInput)

	var tags []string
	if tagsInput != "" {
		for _, t := range strings.Split(tagsInput, ",") {
			t = strings.TrimSpace(t)
			if t != "" {
				tags = append(tags, t)
			}
		}
	}

	fmt.Println("\nEnter prompt content (end with empty line):")
	var lines []string
	for {
		line, _ := reader.ReadString('\n')
		line = strings.TrimSpace(line)
		if line == "" {
			break
		}
		lines = append(lines, line)
	}

	content := strings.Join(lines, "\n")
	if content == "" {
		fmt.Println("Cancelled - no content")
		return
	}

	result, err := v.Create(name, content, tags, "Created via TUI")
	if err != nil {
		fmt.Printf("Error: %v\n", err)
		return
	}

	if result.Success {
		fmt.Printf("\n✓ Created '%s'\n", name)
	} else {
		fmt.Printf("\n✗ Error: %s\n", result.Error)
	}
}

func searchPromptsTUI(v *vault.Vault, reader *bufio.Reader) {
	fmt.Println("\nSearch Prompts\n")

	fmt.Print("Search query (leave empty for all): ")
	query, _ := reader.ReadString('\n')
	query = strings.TrimSpace(query)

	fmt.Print("Filter by tag (optional): ")
	tagFilter, _ := reader.ReadString('\n')
	tagFilter = strings.TrimSpace(tagFilter)

	result, err := v.ListAll()
	if err != nil {
		fmt.Printf("Error: %v\n", err)
		return
	}

	var tags []string
	if tagFilter != "" {
		tags = []string{tagFilter}
	}

	searchResults := vault.SearchPrompts(result.Prompts, query, tags, 20)

	if len(searchResults) == 0 {
		fmt.Println("No results found")
		return
	}

	fmt.Printf("\nSearch Results (%d found)\n\n", len(searchResults))
	fmt.Printf("%-20s %-20s %-6s %s\n", "Name", "Tags", "Score", "Preview")
	fmt.Println(strings.Repeat("-", 80))

	for _, r := range searchResults {
		preview := r.Prompt.Content
		if len(preview) > 40 {
			preview = preview[:40] + "..."
		}
		preview = strings.ReplaceAll(preview, "\n", " ")

		tagsStr := strings.Join(r.Prompt.Tags, ", ")
		fmt.Printf("%-20s %-20s %-6.1f %s\n", r.Prompt.Name, tagsStr, r.Score, preview)
	}
}

func viewTags(v *vault.Vault) {
	result, err := v.ListAll()
	if err != nil {
		fmt.Printf("Error: %v\n", err)
		return
	}

	tagCounts := make(map[string]int)
	for _, p := range result.Prompts {
		for _, tag := range p.Tags {
			tagCounts[tag]++
		}
	}

	if len(tagCounts) == 0 {
		fmt.Println("No tags found")
		return
	}

	fmt.Println("\nTags\n")
	fmt.Printf("%-20s %s\n", "Tag", "Count")
	fmt.Println(strings.Repeat("-", 30))

	// Sort by count
	type tagCount struct {
		Tag   string
		Count int
	}
	var tags []tagCount
	for tag, count := range tagCounts {
		tags = append(tags, tagCount{tag, count})
	}
	for i := 0; i < len(tags)-1; i++ {
		for j := i + 1; j < len(tags); j++ {
			if tags[j].Count > tags[i].Count {
				tags[i], tags[j] = tags[j], tags[i]
			}
		}
	}

	for _, tc := range tags {
		fmt.Printf("%-20s %d\n", tc.Tag, tc.Count)
	}
}

func getPromptTUI(v *vault.Vault, reader *bufio.Reader) {
	fmt.Println("\nGet Prompt\n")

	fmt.Print("Prompt name: ")
	name, _ := reader.ReadString('\n')
	name = strings.TrimSpace(name)
	if name == "" {
		return
	}

	result, err := v.Get(name)
	if err != nil {
		fmt.Printf("Error: %v\n", err)
		return
	}

	if !result.Success {
		fmt.Printf("Error: %s\n", result.Error)
		return
	}

	fmt.Println("\n" + strings.Repeat("-", 60))
	fmt.Println(result.Prompt.Content)
	fmt.Println(strings.Repeat("-", 60))

	fmt.Print("\nCopy to clipboard? (y/n): ")
	answer, _ := reader.ReadString('\n')
	answer = strings.TrimSpace(answer)

	if answer == "y" || answer == "Y" {
		if err := clipboard.WriteAll(result.Prompt.Content); err != nil {
			fmt.Printf("Could not copy: %v\n", err)
		} else {
			fmt.Println("✓ Copied to clipboard!")
		}
	}
}

func deletePromptTUI(v *vault.Vault, reader *bufio.Reader) {
	fmt.Println("\nDelete Prompt\n")

	fmt.Print("Prompt name to delete: ")
	name, _ := reader.ReadString('\n')
	name = strings.TrimSpace(name)
	if name == "" {
		return
	}

	fmt.Printf("Really delete '%s'? (y/n): ", name)
	answer, _ := reader.ReadString('\n')
	answer = strings.TrimSpace(answer)

	if answer != "y" && answer != "Y" {
		fmt.Println("Cancelled")
		return
	}

	result, err := v.Delete(name)
	if err != nil {
		fmt.Printf("Error: %v\n", err)
		return
	}

	if result.Success {
		fmt.Printf("✓ Deleted '%s'\n", name)
	} else {
		fmt.Printf("✗ Error: %s\n", result.Error)
	}
}

func pause() {
	fmt.Print("\nPress Enter to continue...")
	bufio.NewReader(os.Stdin).ReadString('\n')
}

// InteractiveMode is the default command when no args provided
func InteractiveMode() {
	runTUI()
}
