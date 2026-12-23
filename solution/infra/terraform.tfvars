image_repo = "ghcr.io/YOUR_GITHUB_NAME/hostwatch"

environments = {
  staging    = { port = 8081, version = "PASTE_COMMIT_SHA" }
  production = { port = 8082, version = "PASTE_COMMIT_SHA" }
}
