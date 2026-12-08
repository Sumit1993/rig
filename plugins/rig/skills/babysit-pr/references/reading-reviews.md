# Reading every review

List PR comments with their sizes, read a long one by id into a file, list unresolved review threads, and read review bodies (outside-diff, nitpick and additional comments live there):

```bash
gh api --paginate repos/{owner}/{repo}/issues/<n>/comments --jq '.[] | "\(.id) \(.user.login) \(.body|length)"'
gh api repos/{owner}/{repo}/issues/comments/<id> --jq .body > <file>
gh api graphql --paginate -F owner='{owner}' -F repo='{repo}' -F n=<n> -f query='query($owner:String!,$repo:String!,$n:Int!,$endCursor:String){repository(owner:$owner,name:$repo){pullRequest(number:$n){reviewThreads(first:100,after:$endCursor){pageInfo{hasNextPage endCursor} nodes{id isResolved path comments(first:100){nodes{databaseId author{login} body}}}}}}}' --jq '.data.repository.pullRequest.reviewThreads.nodes[] | select(.isResolved | not)'
gh api --paginate repos/{owner}/{repo}/pulls/<n>/reviews --jq '.[] | "\(.user.login) \(.commit_id[0:7])\n\(.body)"'
```
