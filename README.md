# github-recruiter-scraper

A Python tool to find and identify AI/ML engineering talent on GitHub for technical recruitment.

## Features

- 🔍 Search GitHub for relevant LLM/ML repositories
- 👤 Extract top contributors from repositories
- 📊 Score candidates based on activity and experience
- 📁 Export results to CSV for easy review
- 🎯 Filter by location (Bay Area default, customizable)

## Use Case

Finding passive candidates for senior technical roles in AI/ML engineering. Targets engineers who:
- Contribute to open-source LLM projects (LangChain, llama-index, vLLM, etc.)
- Show production ML experience
- Maintain their GitHub activity
- Are respected by the community

## Installation

### Requirements
- Python 3.8 or higher
- GitHub personal access token (free, takes 2 minutes to generate)

### Setup

1. Clone this repository:
```bash
git clone https://github.com/YOUR_USERNAME/github-recruiter-scraper.git
cd github-recruiter-scraper
```

2. Install dependencies:
```bash
pip install requests pandas
```

3. Get a GitHub personal access token:
   - Go to https://github.com/settings/tokens
   - Click "Generate new token"
   - Give it a name (e.g., "recruiter-scraper")
   - Select scopes: `repo`, `user`, `read:user`
   - Click "Generate token"
   - Copy the token (you'll only see it once!)

## Usage

### Basic Usage
```bash
python github_recruiter_scraper.py --token YOUR_GITHUB_TOKEN
```

This searches for AI/ML engineers in the Bay Area and saves results to `farosai_prospects.csv`

### Advanced Options
```bash
python github_recruiter_scraper.py \
  --token ghp_xxxxxxxxxxxx \
  --location "San Francisco" "Bay Area" "Oakland" \
  --output my_prospects.csv \
  --min-stars 25 \
  --repos-per-query 30 \
  --min-activity 50 \
  --show-all
```

**Arguments:**
- `--token`: Your GitHub personal access token (required)
- `--location`: Location keywords to filter by (default: "San Francisco", "Bay Area", "California")
- `--output`: CSV filename for results (default: `farosai_prospects.csv`)
- `--min-stars`: Minimum GitHub stars for repositories (default: 25)
- `--repos-per-query`: Number of repos to check per search (default: 30)
- `--min-activity`: Minimum activity score to include 0-100 (default: 40)
- `--show-all`: Show all prospects regardless of location filter

### Example Output

The script generates a CSV file with columns:
- `username`: GitHub username
- `name`: User's real name
- `profile_url`: Link to their GitHub profile
- `location`: Listed location
- `company`: Listed company/employer
- `bio`: GitHub bio
- `public_repos`: Number of public repositories
- `followers`: Number of followers
- `activity_score`: Calculated activity score (0-100)
- `last_activity`: Date of last activity
- `recent_repos_created`: Number of repos created in last 90 days
- `blog`: Link to personal blog/website

## Search Queries

The script searches for these topics by default:
- LangChain projects
- Llama-index projects
- vLLM projects
- PyTorch + Transformers
- Prompt engineering
- MLflow & ML operations
- LLM fine-tuning
- FastAPI + LLM integration
- Retrieval-augmented generation (RAG)
- LLM API wrappers

## Activity Score Calculation

Candidates are scored 0-100 based on:
- **Public repositories** (0-30 points): More repos = higher score
- **Followers** (0-40 points): Community respect
- **Account age** (0-15 points): Longer = higher score
- **Recent activity** (0-15 points): Active in last 30 days = full points

## Tips for Recruiting

1. **Start with high scorers**: Focus on candidates with 70+ activity scores
2. **Verify on LinkedIn**: Cross-reference candidates on LinkedIn before outreach
3. **Check recent activity**: Recent commits/PRs show they're actively engaged
4. **Review their projects**: Understand what they've built before personalizing outreach
5. **Location matters**: Look for Bay Area candidates or those mentioning "open to relocation"

## Example Outreach Template

Once you've identified a prospect:
```
Hi [Name],

I came across your [project name] on GitHub, and I was impressed by 
how you handled [specific technical aspect]. That kind of 
[production-focused / scalable / well-documented] thinking is rare.

I'm recruiting for an AI Engineering Lead role at [Company]. We're 
building [product description], and your background in [their expertise] 
is exactly what we're looking for.

Would you be open to a quick 20-minute call to explore?

[Your Name]
```

## Limitations & Considerations

- **Rate limiting**: GitHub API has rate limits (60 unauthenticated, 5000 authenticated per hour)
- **Privacy**: Always be respectful when reaching out; GitHub users haven't signed up for recruiting
- **Activity scores**: Scores are relative; context matters more than pure numbers
- **False positives**: Bot contributors may appear; verify profiles manually
- **Limited data**: GitHub activity is just one signal; supplement with LinkedIn, portfolios, etc.

## Contributing

Found a bug or have a feature request? Feel free to open an issue or submit a pull request!

## License

MIT License - feel free to use, modify, and share

## Disclaimer

This tool is designed to help identify passive candidates for legitimate recruiting purposes. 
Always be respectful, transparent about your recruiting intent, and comply with GitHub's Terms of Service.

---

## Questions?

If you run into issues:
1. Check that your GitHub token is valid
2. Verify Python version: `python --version` (should be 3.8+)
3. Ensure dependencies are installed: `pip install requests pandas`
4. Check rate limits: GitHub shows limits in API responses

---

Made with ❤️ for technical recruiters
