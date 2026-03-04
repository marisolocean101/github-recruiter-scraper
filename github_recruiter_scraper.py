#!/usr/bin/env python3
"""
GitHub Recruiter Prospect Scraper for FarosAI AI Engineering Lead Role

This script finds potential candidates for the AI Engineering Lead role by:
1. Searching for relevant LLM/ML projects on GitHub
2. Extracting top contributors
3. Gathering profile information and activity data
4. Exporting results to CSV for easy review

Requirements:
- Python 3.8+
- requests library (install: pip install requests pandas)
- GitHub personal access token (get from github.com/settings/tokens)

Usage:
    python github_recruiter_scraper.py --token YOUR_GITHUB_TOKEN --location "San Francisco" --output prospects.csv
"""

import requests
import json
import csv
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import argparse
from urllib.parse import urljoin
import time

class GitHubRecruiterScraper:
    def __init__(self, github_token: str, rate_limit_delay: float = 0.5):
        """
        Initialize the scraper with GitHub API authentication.
        
        Args:
            github_token: GitHub personal access token
            rate_limit_delay: Delay between requests to respect rate limits (seconds)
        """
        self.token = github_token
        self.headers = {
            "Authorization": f"token {github_token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.base_url = "https://api.github.com"
        self.rate_limit_delay = rate_limit_delay
        self.prospects = []
        
    def search_repositories(self, query: str, min_stars: int = 25, max_results: int = 50) -> List[Dict]:
        """
        Search GitHub for repositories matching query criteria.
        
        Args:
            query: GitHub search query (e.g., "language:python llm")
            min_stars: Minimum stars to filter by
            max_results: Maximum number of repos to return
            
        Returns:
            List of repository dictionaries
        """
        repos = []
        search_url = f"{self.base_url}/search/repositories"
        
        # Paginate through results (GitHub returns max 30 per page)
        per_page = 30
        pages_needed = (max_results // per_page) + 1
        
        for page in range(1, pages_needed + 1):
            params = {
                "q": f"{query} stars:>{min_stars}",
                "sort": "stars",
                "order": "desc",
                "per_page": per_page,
                "page": page
            }
            
            try:
                print(f"  Searching page {page} with query: {query}")
                response = requests.get(search_url, headers=self.headers, params=params)
                response.raise_for_status()
                
                data = response.json()
                repos.extend(data.get("items", []))
                
                if len(repos) >= max_results:
                    return repos[:max_results]
                    
                time.sleep(self.rate_limit_delay)
                
            except requests.exceptions.RequestException as e:
                print(f"  Error searching repositories: {e}")
                break
        
        return repos[:max_results]
    
    def get_repository_contributors(self, owner: str, repo: str, min_contributions: int = 5) -> List[Dict]:
        """
        Get top contributors for a repository.
        
        Args:
            owner: Repository owner
            repo: Repository name
            min_contributions: Minimum contributions to include
            
        Returns:
            List of contributor dictionaries
        """
        contributors_url = f"{self.base_url}/repos/{owner}/{repo}/contributors"
        contributors = []
        
        try:
            params = {
                "per_page": 100,
                "anon": False  # Exclude anonymous contributors
            }
            
            response = requests.get(contributors_url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            for contributor in data:
                if contributor.get("contributions", 0) >= min_contributions:
                    contributors.append({
                        "login": contributor.get("login"),
                        "contributions": contributor.get("contributions"),
                        "avatar_url": contributor.get("avatar_url"),
                        "profile_url": contributor.get("html_url")
                    })
            
            time.sleep(self.rate_limit_delay)
            
        except requests.exceptions.RequestException as e:
            print(f"  Error getting contributors for {owner}/{repo}: {e}")
        
        return contributors[:10]  # Return top 10 contributors per repo
    
    def get_user_profile(self, username: str) -> Optional[Dict]:
        """
        Get detailed profile information for a GitHub user.
        
        Args:
            username: GitHub username
            
        Returns:
            User profile dictionary
        """
        user_url = f"{self.base_url}/users/{username}"
        
        try:
            response = requests.get(user_url, headers=self.headers)
            response.raise_for_status()
            
            user_data = response.json()
            
            # Calculate profile activity score
            activity_score = self._calculate_activity_score(user_data)
            
            profile = {
                "username": user_data.get("login"),
                "name": user_data.get("name", "N/A"),
                "bio": user_data.get("bio", ""),
                "location": user_data.get("location", ""),
                "company": user_data.get("company", ""),
                "blog": user_data.get("blog", ""),
                "public_repos": user_data.get("public_repos"),
                "followers": user_data.get("followers"),
                "following": user_data.get("following"),
                "created_at": user_data.get("created_at"),
                "updated_at": user_data.get("updated_at"),
                "profile_url": user_data.get("html_url"),
                "activity_score": activity_score
            }
            
            time.sleep(self.rate_limit_delay)
            return profile
            
        except requests.exceptions.RequestException as e:
            print(f"  Error getting profile for {username}: {e}")
            return None
    
    def get_user_recent_activity(self, username: str, days: int = 90) -> Dict:
        """
        Analyze user's recent activity (commits, PRs, repos created).
        
        Args:
            username: GitHub username
            days: Number of days to look back
            
        Returns:
            Activity statistics dictionary
        """
        activity = {
            "recent_commits": 0,
            "recent_prs": 0,
            "recent_repos_created": 0,
            "last_activity": None
        }
        
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat() + "Z"
        
        try:
            # Get recent repositories created by user
            repos_url = f"{self.base_url}/users/{username}/repos"
            params = {"sort": "created", "per_page": 30}
            response = requests.get(repos_url, headers=self.headers, params=params)
            response.raise_for_status()
            
            repos = response.json()
            for repo in repos:
                if repo.get("created_at", "") > cutoff_date:
                    activity["recent_repos_created"] += 1
                if repo.get("updated_at", ""):
                    activity["last_activity"] = repo.get("updated_at")
            
            time.sleep(self.rate_limit_delay)
            
        except requests.exceptions.RequestException as e:
            print(f"  Error getting recent activity for {username}: {e}")
        
        return activity
    
    def _calculate_activity_score(self, user_data: Dict) -> float:
        """
        Calculate an activity score based on GitHub profile metrics.
        Higher score = more active user.
        
        Args:
            user_data: User data from GitHub API
            
        Returns:
            Activity score (0-100)
        """
        score = 0
        
        # Public repos (weighted: max 30 points)
        public_repos = user_data.get("public_repos", 0)
        score += min(30, public_repos / 2)
        
        # Followers (weighted: max 40 points)
        followers = user_data.get("followers", 0)
        score += min(40, followers / 5)
        
        # Account age (weighted: max 15 points)
        created_at = user_data.get("created_at", "")
        if created_at:
            created_date = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
            days_active = (datetime.now(created_date.tzinfo) - created_date).days
            score += min(15, days_active / 300)  # 5 years = 15 points
        
        # Recent activity (has updated profile recently: max 15 points)
        updated_at = user_data.get("updated_at", "")
        if updated_at:
            updated_date = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
            days_since_update = (datetime.now(updated_date.tzinfo) - updated_date).days
            if days_since_update < 30:
                score += 15
            elif days_since_update < 90:
                score += 10
            elif days_since_update < 180:
                score += 5
        
        return min(100, score)
    
    def filter_prospects(self, 
                        location_keywords: Optional[List[str]] = None,
                        min_activity_score: int = 40,
                        min_followers: int = 10) -> List[Dict]:
        """
        Filter prospects based on criteria.
        
        Args:
            location_keywords: Keywords to match in location (e.g., ["San Francisco", "Bay Area"])
            min_activity_score: Minimum activity score
            min_followers: Minimum followers
            
        Returns:
            Filtered prospects list
        """
        filtered = []
        
        for prospect in self.prospects:
            # Activity score filter
            if prospect.get("activity_score", 0) < min_activity_score:
                continue
            
            # Followers filter
            if prospect.get("followers", 0) < min_followers:
                continue
            
            # Location filter
            if location_keywords:
                location = prospect.get("location", "").lower()
                if not any(keyword.lower() in location for keyword in location_keywords):
                    # If no location match, still include if activity is exceptional
                    if prospect.get("activity_score", 0) < 70:
                        continue
            
            filtered.append(prospect)
        
        return filtered
    
    def run_scrape(self, search_queries: List[str], min_stars: int = 25, repos_per_query: int = 30):
        """
        Execute the full scraping workflow.
        
        Args:
            search_queries: List of GitHub search queries
            min_stars: Minimum stars for repos
            repos_per_query: Number of repos to check per query
        """
        seen_users = set()
        
        for query in search_queries:
            print(f"\n🔍 Searching: {query}")
            repos = self.search_repositories(query, min_stars=min_stars, max_results=repos_per_query)
            print(f"   Found {len(repos)} repositories")
            
            for repo in repos:
                owner = repo.get("owner", {}).get("login")
                repo_name = repo.get("name")
                stars = repo.get("stargazers_count", 0)
                
                print(f"  📦 {owner}/{repo_name} ({stars} stars)")
                
                contributors = self.get_repository_contributors(owner, repo_name, min_contributions=3)
                
                for contributor in contributors:
                    username = contributor.get("login")
                    
                    # Skip if we've already processed this user
                    if username in seen_users:
                        continue
                    
                    seen_users.add(username)
                    
                    print(f"    👤 {username} ({contributor.get('contributions')} contributions)")
                    
                    # Get full profile
                    profile = self.get_user_profile(username)
                    if not profile:
                        continue
                    
                    # Get recent activity
                    activity = self.get_user_recent_activity(username)
                    profile.update(activity)
                    
                    # Add to prospects
                    self.prospects.append(profile)
        
        print(f"\n✅ Scraping complete! Found {len(self.prospects)} unique prospects")
    
    def export_to_csv(self, filename: str, prospects: Optional[List[Dict]] = None):
        """
        Export prospects to CSV file.
        
        Args:
            filename: Output CSV filename
            prospects: List of prospects (uses all if not specified)
        """
        if prospects is None:
            prospects = self.prospects
        
        if not prospects:
            print("No prospects to export!")
            return
        
        # Sort by activity score
        prospects = sorted(prospects, key=lambda x: x.get("activity_score", 0), reverse=True)
        
        fieldnames = [
            "username",
            "name",
            "profile_url",
            "location",
            "company",
            "bio",
            "public_repos",
            "followers",
            "activity_score",
            "last_activity",
            "recent_repos_created",
            "blog"
        ]
        
        try:
            with open(filename, "w", newline="", encoding="utf-8") as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for prospect in prospects:
                    writer.writerow({field: prospect.get(field, "") for field in fieldnames})
            
            print(f"\n📊 Exported {len(prospects)} prospects to {filename}")
            
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
    
    def print_top_prospects(self, count: int = 10):
        """
        Print top prospects to console.
        
        Args:
            count: Number of top prospects to display
        """
        sorted_prospects = sorted(
            self.prospects, 
            key=lambda x: x.get("activity_score", 0), 
            reverse=True
        )[:count]
        
        print(f"\n🌟 Top {count} Prospects:\n")
        print("-" * 100)
        
        for i, prospect in enumerate(sorted_prospects, 1):
            print(f"{i}. {prospect.get('name', prospect.get('username'))}")
            print(f"   Username: {prospect.get('username')}")
            print(f"   Location: {prospect.get('location', 'Not specified')}")
            print(f"   Company: {prospect.get('company', 'Not specified')}")
            print(f"   Bio: {prospect.get('bio', 'No bio')}")
            print(f"   Public Repos: {prospect.get('public_repos')}")
            print(f"   Followers: {prospect.get('followers')}")
            print(f"   Activity Score: {prospect.get('activity_score'):.1f}/100")
            print(f"   Last Activity: {prospect.get('last_activity', 'Unknown')}")
            print(f"   GitHub: {prospect.get('profile_url')}")
            print("-" * 100)


def main():
    parser = argparse.ArgumentParser(
        description="Scrape GitHub for AI/ML engineering prospects for FarosAI"
    )
    parser.add_argument(
        "--token",
        required=True,
        help="GitHub personal access token (get from github.com/settings/tokens)"
    )
    parser.add_argument(
        "--location",
        nargs="*",
        default=["San Francisco", "Bay Area", "California"],
        help="Location keywords to filter by (default: San Francisco Bay Area California)"
    )
    parser.add_argument(
        "--output",
        default="farosai_prospects.csv",
        help="Output CSV filename (default: farosai_prospects.csv)"
    )
    parser.add_argument(
        "--min-stars",
        type=int,
        default=25,
        help="Minimum GitHub stars to include repos (default: 25)"
    )
    parser.add_argument(
        "--repos-per-query",
        type=int,
        default=30,
        help="Number of repos to check per search query (default: 30)"
    )
    parser.add_argument(
        "--min-activity",
        type=int,
        default=40,
        help="Minimum activity score to include (0-100, default: 40)"
    )
    parser.add_argument(
        "--show-all",
        action="store_true",
        help="Show all prospects, not just location-filtered"
    )
    
    args = parser.parse_args()
    
    # GitHub search queries for AI/ML engineers
    search_queries = [
        "language:python langchain stars:>50",
        "language:python llama-index stars:>50",
        "language:python vllm stars:>50",
        "language:python pytorch transformer stars:>50",
        "language:python prompt engineering stars:>25",
        "language:python mlflow OR 'weights and biases' stars:>25",
        "language:python llm fine-tuning stars:>25",
        "language:python fastapi llm OR ai stars:>25",
        "language:python rag retrieval augmented stars:>25",
        "language:python openai api wrapper stars:>25"
    ]
    
    print("🚀 FarosAI GitHub Recruiter Prospect Scraper")
    print("=" * 100)
    print(f"Starting scrape at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Searching {len(search_queries)} queries...")
    print()
    
    # Initialize scraper
    scraper = GitHubRecruiterScraper(args.token)
    
    # Run scraping
    scraper.run_scrape(search_queries, min_stars=args.min_stars, repos_per_query=args.repos_per_query)
    
    # Filter prospects
    if args.show_all:
        filtered_prospects = scraper.prospects
        print(f"\nShowing all {len(filtered_prospects)} prospects (no location filter)")
    else:
        filtered_prospects = scraper.filter_prospects(
            location_keywords=args.location,
            min_activity_score=args.min_activity
        )
        print(f"\nFiltered to {len(filtered_prospects)} prospects in: {', '.join(args.location)}")
    
    # Export to CSV
    scraper.export_to_csv(args.output, filtered_prospects)
    
    # Print top prospects
    scraper.print_top_prospects(count=15)
    
    print(f"\n✨ All data exported to: {args.output}")
    print("Next steps: Review the CSV, visit profiles, and start personalized outreach!")


if __name__ == "__main__":
    main()
