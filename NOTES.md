# NOTES
- Fixed case-sensitive city alias lookup by normalizing city input before matching.
- Fixed experience parsing to use the lowest number in ranges such as `0-2 yrs`.
- Fixed duplicate detection to compare company, title, and normalized city case-insensitively.
- Kept duplicate identity based on company + title + city; URL tracking parameters do not affect that identity.
- Added the required `search()` function with optional city, role, and fresher filters.
- Sorted search results newest first using `posted_on`; missing/invalid dates sort last.
- Added `GET /jobs` using Python's standard-library HTTP server; no framework dependency was needed.
- Removed reliance on exact input casing; did not edit the provided tests or job data.
