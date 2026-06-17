# Day-1 Eval Card

This card mirrors the root `eval-card.md` for review-local navigation.

The Day-1 gate is `scripts/verify.ps1 -ExpectBadInputFail`. Passing means:

- required Python packages import
- Cassie XML loads through the ASCII-safe MuJoCo loader
- smoke metrics rerun deterministically
- golden bounds hold
- manifest SHA256 matches
- missing XML sentinel fails as expected
