# Approval checklist

## Offline release

- [x] Twelve requested lists bound to published order, lures, rates, BAS and the October foil freeze.
- [x] Frozen study design, trial IDs, model settings, scorers and analysis plan.
- [x] Offline checks for length, prompt budget, output budget, leakage, placement and hash reproduction.
- [x] Historical NVIDIA comparability and Qwen3 alternatives documented.

## Joint decision and release to collection

- [ ] Phoebe records approval or amendments for v1.0.0 and the recommended model role.
- [ ] Diya records approval or amendments for the same release. Record mentor review under the team's agreed process.
- [ ] Confirm account quota, pricing, permissions and model/context support. Budget for 288 experimental calls, 12 contingent experimental retries, and four separately authorized synthetic attempts.
- [ ] Verify the collection runner with mocked replies against the frozen ledger before dispatch. Check canonical bytes, fresh chats, retry and stop logic, token parity, and recovery after interruption. Verify that the archive retains failed attempts and every terminal status.
- [ ] Approve the invented-only gate materials and roster separately. After authorization, run the four-slot gate unchanged and retain identity, parity, format, and answer evidence. Any failing slot blocks collection.
- [ ] After a passed gate, record explicit authorization to collect the 288 frozen target trials. Use a new run directory for raw outcomes.

Reference the version and [checksum ledger](SHA256SUMS) in separate dated approval and gate records.
