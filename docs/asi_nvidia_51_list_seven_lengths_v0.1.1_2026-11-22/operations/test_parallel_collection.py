"""Test the parallel collector using only in-memory synthetic transport."""
import asyncio
from contextlib import redirect_stdout
import io
import itertools
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import parallel_collection as p
from test_initial_batch import response

SLOTS = p.scoring_slots(p.rows(p.RELEASE / "trial_manifest.csv")[586:590])
KEYS = ["nvapi-" + "A"*20, "nvapi-" + "B"*20]


def authorization(concurrency=2, count=2, **overrides):
    limits = dict(attempts=6, input=9_000_000, output=2048)
    return dict(dict(manifest_sha256=p.MANIFEST_SHA, checkpoint=586, endpoint=p.ENDPOINT,
                     live_authorized=True, billing_risk_accepted=True, concurrency=concurrency,
                     accounts={"shared":dict(limits, concurrency=concurrency)},
                     credentials=[dict(alias=f"key{i}", account="shared", authorized=True, not_exposed=True, source="operator")
                                  for i in range(count)],
                     verified_account_limits=concurrency>2, parallel_performance_reviewed=concurrency>2, limit_evidence="synthetic", **limits), **overrides)


class ParallelTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        paused = patch.object(p.time, "time", side_effect=lambda: next(self.clock))
        self.clock = itertools.count(100, 10)
        paused.start()
        self.addCleanup(paused.stop)
        output = redirect_stdout(io.StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)
        self.payloads = p.FrozenPayloads(SLOTS)
        self.by_hash = {s["payload_sha256"]:s for s in SLOTS}

    def collector(self, transport, slots=SLOTS, **settings):
        return p.Collection(slots, self.directory, authorization(**settings), KEYS, transport)

    async def test_battery_pause_survives_restart_and_recovers(self):
        async def forbidden(*_):
            self.fail("Dispatched while power was unsafe")
        runner = self.collector(forbidden)
        runner.power_probe = lambda: (False, 19)
        self.assertFalse(await runner.power_allows_dispatch())
        runner.progress(len(SLOTS))
        resumed = p.Collection(SLOTS, self.directory, authorization(), KEYS, forbidden,
                               power_probe=lambda: (False, 29))
        self.assertFalse(await resumed.power_allows_dispatch())
        resumed.power_probe = lambda: None
        self.assertFalse(await resumed.power_allows_dispatch())
        self.assertTrue(resumed.battery_paused)
        resumed.power_probe = lambda: (False, 30)
        self.assertTrue(await resumed.power_allows_dispatch())
        resumed.power_probe = lambda: (False, 20)
        self.assertTrue(await resumed.power_allows_dispatch())
        resumed.power_probe = lambda: (False, 19)
        self.assertFalse(await resumed.power_allows_dispatch())
        resumed.power_probe = lambda: (True, 19)
        self.assertTrue(await resumed.power_allows_dispatch())

    async def test_power_wait_does_not_archive_or_reserve_an_attempt(self):
        sent = []
        async def transport(body, _):
            sent.append(p.sha(body))
            return response(self.by_hash[p.sha(body)])
        runner = self.collector(transport, slots=SLOTS[:1])
        def power_probe():
            if not runner.battery_paused:
                return False, 19
            self.assertEqual(runner.reserved["global"]["attempts"], 0)
            self.assertFalse(list(self.directory.glob("*.start.json")))
            self.assertEqual(json.loads((self.directory / "status.json").read_text())["state"], "paused")
            return False, 30
        runner.power_probe = power_probe
        with patch.object(p, "POWER_CHECK_INTERVAL", 0):
            await runner.run()
        self.assertEqual(sent, [SLOTS[0]["payload_sha256"]])
        self.assertFalse(runner.battery_paused)
        self.assertEqual(len(runner.completed), 1)

    async def test_two_and_four_out_of_order(self):
        for count in (2, 4):
            with tempfile.TemporaryDirectory() as tmp:
                self.directory = Path(tmp)
                entered = []
                finished = []
                in_flight = 0
                peak = 0
                async def transport(body, key):
                    nonlocal peak, in_flight
                    slot = self.by_hash[p.sha(body)]
                    index = len(entered)
                    entered.append((slot["call_id"], key))
                    in_flight += 1
                    peak = max(peak, in_flight)
                    await asyncio.sleep(.006 if index == 0 else .001)
                    in_flight -= 1
                    finished.append(slot["call_id"])
                    return response(slot)
                runner = self.collector(transport, concurrency=count)
                await runner.run()
                self.assertEqual(peak,count)
                self.assertNotEqual(entered[0][0],finished[0])
                self.assertEqual(len(runner.completed),4)
                # Physical archive is reparsed and independently rescored without sending.
                async def duplicate(*_): self.fail("Unexpected duplicate")
                resumed = self.collector(duplicate, concurrency=count)
                await resumed.run()
                self.assertEqual(runner.completed,resumed.completed)
                self.assertEqual(len({key for _,key in entered}),2)

    async def test_shared_budget_and_token_reservations(self):
        async def transport(body,_): return response(self.by_hash[p.sha(body)])
        limits=dict(attempts=1,input=9_000_000,output=2048,concurrency=2)
        runner=self.collector(transport,accounts={"shared":limits})
        await runner.run()
        self.assertEqual(runner.reserved["global"]["attempts"],1)
        self.assertEqual(len(runner.completed),1)
        self.assertIn("exhausted",runner.stopped)

    def test_rolling_account_limit_and_four_worker_guard(self):
        account = dict(attempts=6,input=9_000_000,output=2048,concurrency=2,requests_per_minute=1)
        runner=self.collector(None,accounts={"shared":account})
        runner.pacing["shared"]=[(100,100)]
        self.assertEqual(runner.rate_ready("shared",account,SLOTS[0],120),160)
        self.assertEqual(runner.rate_ready("shared",account,SLOTS[0],161),161)
        with self.assertRaises(p.Blocked):
            p.plan(authorization(concurrency=4,parallel_performance_reviewed=False),2)

    async def test_token_budget_fails_before_transport(self):
        async def should_not_send(*_): self.fail("Budget failed")
        runner=self.collector(should_not_send,input=int(SLOTS[0]["prompt_tokens"])-1)
        await runner.run()
        self.assertFalse(list(self.directory.glob("*.start.json")))

    async def test_429_retries_same_credential_and_honors_quota(self):
        used=[]
        async def transport(body, key):
            used.append(key)
            if len(used) == 1: return (429,b'{}',None,{"retry-after":"10"})
            return response(self.by_hash[p.sha(body)])
        runner=self.collector(transport,slots=SLOTS[:1],retries=1)
        await runner.run()
        self.assertEqual(used,[KEYS[0],KEYS[0]])
        self.assertEqual(runner.retries,1)
        self.assertEqual(len(runner.completed),1)
        self.assertGreater(runner.pause_until,0)

    async def test_worker_failure_cancels_future_dispatch_and_drains(self):
        for mode in ("raise", "cancel", "timeout"):
            with tempfile.TemporaryDirectory() as tmp:
                self.directory=Path(tmp)
                async def transport(body,_):
                    if p.sha(body)==SLOTS[0]["payload_sha256"]:
                        if mode=="raise": raise RuntimeError(KEYS[0])
                        if mode=="cancel": raise asyncio.CancelledError
                        return None,b"", "timeout", {}
                    await asyncio.sleep(.01)
                    return response(self.by_hash[p.sha(body)])
                runner=self.collector(transport)
                await runner.run()
                self.assertEqual(len(runner.unresolved),1)
                self.assertEqual(len(runner.completed),1)
                async def duplicate(*_): self.fail("Unresolved trial resent")
                resumed=self.collector(duplicate)
                await resumed.run()
                self.assertTrue(resumed.stopped)
                self.assertEqual(runner.completed,resumed.completed)

    def test_transport_does_not_claim_send_stage_for_unclassified_connection_errors(self):
        for stage in ("connect", "request", "getresponse"):
            with self.subTest(stage=stage):
                connection = MagicMock()
                getattr(connection, stage).side_effect = ConnectionError("synthetic fault")
                with patch("collector_v1.http.client.HTTPSConnection", return_value=connection):
                    result = p.send(b"{}", KEYS[0])
                self.assertEqual(result, (None, b"", "connection", {}))
                connection.close.assert_called_once()

    async def test_two_ambiguous_connections_remain_charged_and_block_archive_replay(self):
        both_started = asyncio.Event()
        sent = []
        async def transport(body, _):
            sent.append(p.sha(body))
            if len(sent) == 2:
                both_started.set()
            await both_started.wait()
            return None, b"", "connection", {}

        runner = self.collector(transport)
        await runner.run()
        attempted = {slot["call_id"] + ".1" for slot in SLOTS[:2]}
        self.assertEqual(runner.unresolved, attempted)
        self.assertFalse(runner.completed)
        self.assertEqual(runner.reserved["shared"]["attempts"], 2)
        self.assertEqual(runner.reserved["shared"]["input"],
                         sum(int(slot["prompt_tokens"]) for slot in SLOTS[:2]))
        before = {path.name: path.read_bytes() for path in self.directory.glob("*.1.*")}

        async def no_dispatch(*_):
            self.fail("Replay attempted to dispatch after an ambiguous connection")

        replayed = self.collector(no_dispatch)
        await replayed.run()
        self.assertEqual(replayed.unresolved, attempted)
        self.assertEqual(replayed.reserved["global"], runner.reserved["global"])
        self.assertFalse(replayed.completed)
        self.assertEqual(len(sent), 2)
        self.assertEqual({path.name: path.read_bytes() for path in self.directory.glob("*.1.*")}, before)

    async def test_invalid_credential_and_quota_stop(self):
        for status,raw in ((401,b"{}"),(429,b'{"error":"quota"}')):
            with tempfile.TemporaryDirectory() as tmp:
                self.directory=Path(tmp)
                async def transport(*_): return status,raw,None,{}
                runner=self.collector(transport)
                await runner.run()
                self.assertTrue(runner.stopped)
                self.assertFalse(runner.completed)
                self.assertLessEqual(runner.reserved["global"]["attempts"],2)

    async def test_secret_echo_is_redacted(self):
        async def transport(*_): return 200, KEYS[1].encode(),None,{"warning":KEYS[0]}
        runner=self.collector(transport,slots=SLOTS[:1])
        await runner.run()
        self.assertTrue(runner.stopped)
        for file in self.directory.iterdir():
            self.assertTrue(all(key.encode() not in file.read_bytes() for key in KEYS))

    async def test_cancelled_parent_drains_started_workers(self):
        active=asyncio.Event()
        async def transport(body,_):
            active.set()
            await asyncio.sleep(.01)
            return response(self.by_hash[p.sha(body)])
        runner=self.collector(transport)
        job=asyncio.create_task(runner.run())
        await active.wait()
        job.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await job
        self.assertEqual(runner.reserved["global"]["attempts"],2)
        self.assertEqual(len(runner.completed),2)

    def test_owner_permissions_and_collaborator_confirmation(self):
        path=self.directory/"auth.json"
        path.write_text(json.dumps({"NVIDIA_API_KEYS":KEYS}))
        path.chmod(0o644)
        with self.assertRaises(p.Blocked): p.credentials(path,{})
        path.chmod(0o600)
        self.assertEqual(len(p.credentials(path,{})),2)
        record=authorization()
        record["credentials"][0]["source"]="collaborator"
        with self.assertRaises(p.Blocked): p.plan(record,len(KEYS))



    async def slot_587_recovery_fixture(self):
        async def reject(*_):
            return 403, b'{"detail":"Authorization failed"}', None, {}
        original = authorization()
        original["credentials"][0]["alias"] = "key1"
        original["credentials"][1]["alias"] = "key2"
        prior = p.Collection(SLOTS[:1], self.directory, original, KEYS, reject)
        await prior.run()
        original_digest = p.sha(json.dumps(original, sort_keys=True).encode())
        (self.directory / "authorization.sha256").write_text(original_digest)
        artifacts = prior.files(p.RECOVERY_TRIAL + ".1")
        limits = dict(attempts=3709, input=955851576, output=261304,
                      concurrency=2, spacing_seconds=5)
        record = authorization(count=1, accounts={"shared": dict(limits)}, retries=11,
                               estimated_cost_warning_usd=100, **limits)
        record["credentials"] = [dict(alias="legacy", account="shared", authorized=True,
                                      source="historical_local_configuration", not_exposed=None)]
        key = "nvapi-" + "Z" * 20
        record["slot_587_recovery"] = dict(
            credential_sha256=p.sha(key.encode()), owner_authorization_basis="reported_specific_owner_confirmation",
            credential_source="repository_dotenv", exposure_status="unverified",
            original_authorization_sha256=original_digest,
            original_artifact_sha256={name:p.sha(path.read_bytes()) for name,path in artifacts.items()},
        )
        return record, key, artifacts

    async def test_slot_587_recovery_waits_for_validation_and_replays_once(self):
        record, key, artifacts = await self.slot_587_recovery_fixture()
        observed = []
        async def accept(body, supplied_key):
            self.assertEqual(supplied_key, key)
            slot = self.by_hash[p.sha(body)]
            if not observed:
                self.assertEqual(body, artifacts["request"].read_bytes())
                await asyncio.sleep(.005)
            else:
                self.assertTrue(runner.files(p.RECOVERY_TRIAL + ".2")["finish.json"].exists())
                self.assertIn(p.RECOVERY_TRIAL, runner.completed)
            observed.append(slot["call_id"])
            return response(slot)
        runner = p.Collection(SLOTS, self.directory, record, [key], accept)
        await runner.run()
        self.assertEqual(len(runner.completed), 4)
        self.assertEqual(runner.reserved["shared"]["attempts"], 5)
        self.assertEqual(runner.retries, 1)
        async def no_duplicate(*_):
            self.fail("Replay must not send any completed trial")
        replayed = p.Collection(SLOTS, self.directory, record, [key], no_duplicate)
        await replayed.run()
        self.assertEqual(replayed.completed, runner.completed)

    async def test_slot_587_recovery_stops_on_rejection_or_incomplete_response(self):
        record, key, _ = await self.slot_587_recovery_fixture()
        async def reject(*_):
            return 403, b'{"detail":"Authorization failed"}', None, {}
        runner = p.Collection(SLOTS, self.directory, record, [key], reject)
        await runner.run()
        self.assertFalse(runner.completed)
        self.assertEqual(runner.reserved["global"]["attempts"], 2)
        self.assertIn(p.RECOVERY_TRIAL + ".2", runner.stopped)
        runner.files(p.RECOVERY_TRIAL + ".2")["finish.json"].unlink()
        offline = p.Collection(SLOTS, self.directory, record, [key], None)
        offline.replay()
        self.assertEqual(offline.unresolved, {p.RECOVERY_TRIAL + ".2"})

    async def test_slot_587_recovery_rejects_changed_receipt_or_credential(self):
        record, key, artifacts = await self.slot_587_recovery_fixture()
        with self.assertRaisesRegex(p.Blocked, "recovery authorization"):
            p.plan(record, 1, keys=[KEYS[0]])
        artifacts["response"].write_bytes(b"{}")
        runner = p.Collection(SLOTS, self.directory, record, [key], None)
        with self.assertRaisesRegex(p.Blocked, "binding changed"):
            runner.replay()


    async def connection_recovery_fixture(self):
        record, key, _ = await self.slot_587_recovery_fixture()
        slots = p.scoring_slots(p.rows(p.RELEASE / "trial_manifest.csv")[604:607])
        roster = [SLOTS[0], *slots]
        payloads = {slot["payload_sha256"]: slot for slot in roster}
        synchronized = asyncio.Event()
        ambiguous = []
        async def transport(body, _):
            slot = payloads[p.sha(body)]
            if slot["call_id"] == p.RECOVERY_TRIAL:
                return response(slot)
            ambiguous.append(slot["call_id"])
            if len(ambiguous) == 2:
                synchronized.set()
            await synchronized.wait()
            return None, b"", "connection", {}
        initial = p.Collection(roster, self.directory, record, [key], transport)
        await initial.run()
        self.assertEqual(initial.unresolved, {call + ".1" for call in p.CONNECTION_RECOVERY_TRIALS})
        (self.directory / "recovery-authorization.sha256").write_text(p.sha(json.dumps(record, sort_keys=True).encode()))
        record["connection_recovery"] = dict(
            duplicate_usage_and_billing_accepted=True, replacement_attempts_authorized=True,
            original_artifact_sha256={
                call: {name: p.sha(path.read_bytes())
                       for name, path in initial.files(call + ".1").items()}
                for call in p.CONNECTION_RECOVERY_TRIALS
            })
        return record, key, roster, payloads

    async def test_approved_connection_replacements_validate_before_later_dispatch(self):
        record, key, roster, payloads = await self.connection_recovery_fixture()
        seen = []
        async def transport(body, supplied_key):
            self.assertEqual(supplied_key, key)
            slot = payloads[p.sha(body)]
            call = slot["call_id"]
            if call in p.CONNECTION_RECOVERY_TRIALS:
                self.assertEqual(body, runner.files(call + ".1")["request"].read_bytes())
                await asyncio.sleep(.005)
            else:
                self.assertTrue(set(p.CONNECTION_RECOVERY_TRIALS) <= runner.completed.keys())
            seen.append(call)
            return response(slot)
        runner = p.Collection(roster, self.directory, record, [key], transport)
        await runner.run()
        self.assertEqual(set(seen[:2]), set(p.CONNECTION_RECOVERY_TRIALS))
        self.assertEqual(len(seen), 3)
        self.assertEqual(len(runner.completed), 4)
        self.assertEqual(runner.reserved["global"]["attempts"], 7)
        self.assertEqual(runner.retries, 3)
        replayed = p.Collection(roster, self.directory, record, [key], None)
        self.assertFalse(replayed.replay())
        self.assertEqual(replayed.completed, runner.completed)

    async def test_ambiguous_replacement_is_not_repeated_and_requires_explicit_approval(self):
        record, key, roster, _ = await self.connection_recovery_fixture()
        record["connection_recovery"]["replacement_attempts_authorized"] = False
        with self.assertRaisesRegex(p.Blocked, "one-time authorization"):
            p.plan(record, 1, keys=[key])
        record["connection_recovery"]["replacement_attempts_authorized"] = True
        async def ambiguous(*_):
            return None, b"", "connection", {}
        runner = p.Collection(roster, self.directory, record, [key], ambiguous)
        await runner.run()
        self.assertTrue(runner.unresolved)
        self.assertEqual(set(runner.completed), {p.RECOVERY_TRIAL})
        async def no_dispatch(*_):
            self.fail("Unresolved replacement dispatched again")
        resumed = p.Collection(roster, self.directory, record, [key], no_dispatch)
        await resumed.run()
        self.assertEqual(resumed.unresolved, runner.unresolved)
        self.assertEqual(resumed.reserved["global"], runner.reserved["global"])



    async def overnight_fixture(self, *, duplicate_usage=True, budget=2):
        record, key, roster, payloads = await self.connection_recovery_fixture()
        extra = p.scoring_slots(p.rows(p.RELEASE / "trial_manifest.csv")[902:906])
        roster += extra
        payloads.update({slot["payload_sha256"]: slot for slot in extra})
        async def transport(body, _):
            slot = payloads[p.sha(body)]
            if slot["call_id"] == p.OVERNIGHT_TRIAL:
                return None, b"", "connection", {}
            return response(slot)
        before = p.Collection(roster[:5], self.directory, record, [key], transport)
        # Use a single outstanding slot at the simulated checkpoint so the
        # archived block matches a prior dispatch with no valid .2.
        await before.run()
        self.assertIn(p.OVERNIGHT_TRIAL + ".1", before.unresolved)
        (self.directory / "connection-recovery-authorization.sha256").write_text(
            p.sha(json.dumps(record, sort_keys=True).encode()))
        record["overnight_recovery"] = dict(
            slot_903_replacement_authorized=True, slot_903_duplicate_usage_accepted=True,
            slot_903_artifacts={name:p.sha(path.read_bytes())
                                for name,path in before.files(p.OVERNIGHT_TRIAL + ".1").items()},
            automatic=dict(p.OVERNIGHT_CAPS, attempts=budget, owner_authorized=True,
                           duplicate_usage_accepted=duplicate_usage))
        return record, key, roster, payloads

    async def test_overnight_recovery_is_replayed_and_never_duplicates_scored_slots(self):
        record, key, roster, payloads = await self.overnight_fixture()
        target = roster[-3]["call_id"]
        seen = []
        async def transport(body, _):
            slot = payloads[p.sha(body)]
            call = slot["call_id"]
            if call == target and call not in seen:
                seen.append(call)
                return None, b"", "connection", {}
            seen.append(call)
            return response(slot)
        runner = p.Collection(roster, self.directory, record, [key], transport)
        await runner.run()
        self.assertEqual(seen.count(target), 2)
        self.assertIn(target + ".1", runner.unknown_outcomes)
        self.assertFalse(runner.unresolved)
        self.assertEqual(runner.automatic_reserved["attempts"], 1)
        replayed = p.Collection(roster, self.directory, record, [key], None)
        self.assertFalse(replayed.replay())
        self.assertEqual(replayed.completed, runner.completed)
        self.assertEqual(replayed.unknown_outcomes, runner.unknown_outcomes)

    async def test_overnight_budget_and_interrupted_replacement_keep_originals(self):
        record, key, roster, payloads = await self.overnight_fixture(budget=1)
        target = roster[-3]["call_id"]
        seen = []
        async def transport(body, _):
            slot = payloads[p.sha(body)]
            call = slot["call_id"]
            seen.append(call)
            if call == target:
                if seen.count(call) == 1:
                    return None, b"", "presend", {}
                raise asyncio.CancelledError
            return response(slot)
        runner = p.Collection(roster, self.directory, record, [key], transport)
        await runner.run()
        self.assertIn(target + ".2", runner.unresolved)
        self.assertEqual(runner.automatic_reserved["attempts"], 1)
        replayed = p.Collection(roster, self.directory, record, [key], None)
        replayed.replay()
        self.assertIn(target + ".2", replayed.unresolved)
        self.assertTrue(replayed.stopped)
        self.assertFalse(replayed.files(target + ".3")["start.json"].exists())

    def test_overnight_http_and_duplicate_risk_rules(self):
        for status,error,header,duplicate,allowed in (
            (None,"presend",None,False,True), (None,"connection",None,False,False),
            (None,"connection",None,True,True), (503,None,None,False,False),
            (503,None,None,True,True), (403,"connection",None,True,False),
            (429,None,"45",False,True), (429,None,"121",True,False),
            (429,None,"invalid",True,False), (429,None,None,True,False),
        ):
            with self.subTest(status=status,error=error,header=header,duplicate=duplicate):
                runner = self.collector(None)
                runner.automatic = dict(p.OVERNIGHT_CAPS, duplicate_usage_accepted=duplicate)
                start=dict(attempt=1,attempt_id="demo.1",trial_id="demo",alias="key0",overnight_policy=True)
                received=dict(http_status=status,transport_error=error,ended=100,
                              headers={"retry-after":header} if header else {})
                actual=runner.automatic_retry(start,{"classification":"retryable_failure"},received,b"{}")
                self.assertEqual(bool(actual),allowed)
                if header=="45":
                    self.assertEqual(runner.pause_until,145)

    def test_new_transport_marks_only_proven_presend_failures(self):
        for stage, expected in (("connect","presend"),("request","connection"),("getresponse","connection")):
            with self.subTest(stage=stage):
                conn=MagicMock()
                getattr(conn,stage).side_effect=ConnectionError("synthetic")
                with patch("collector_v1.http.client.HTTPSConnection",return_value=conn):
                    self.assertEqual(p.send(b"{}",KEYS[0],distinguish_presend=True)[2],expected)



    async def skip_revisit_fixture(self):
        record, key, roster, payloads = await self.overnight_fixture()
        old = record.pop("overnight_recovery")
        record["skip_revisit"] = dict(unattempted_only_authorized=True,
                                      slot_903_artifacts=old["slot_903_artifacts"])
        return record, key, roster, payloads

    async def test_skip_revisit_continues_and_reports_without_resending(self):
        record, key, roster, payloads = await self.skip_revisit_fixture()
        pending = roster[-3:]
        seen = []
        active = 0
        peak = 0
        async def transport(body, _):
            nonlocal active, peak
            slot = payloads[p.sha(body)]
            seen.append(slot["call_id"])
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(.005)
            active -= 1
            if slot == pending[0]:
                return None, b"", "timeout", {}
            return response(slot)
        runner = p.Collection(roster, self.directory, record, [key], transport)
        await runner.run()
        self.assertEqual(seen, [slot["call_id"] for slot in pending])
        self.assertEqual(peak, 2)
        self.assertEqual(runner.unresolved, {p.OVERNIGHT_TRIAL + ".1", pending[0]["call_id"] + ".1"})
        self.assertFalse(runner.stopped)
        replayed = p.Collection(roster, self.directory, record, [key], None)
        self.assertFalse(replayed.replay())
        self.assertEqual(replayed.completed, runner.completed)
        replayed.finish_first_pass(0, len(roster))
        report = p.read(self.directory / "first-pass-report.json")
        self.assertFalse(report["scientifically_complete"])
        self.assertEqual(len(report["unresolved"]), 2)
        self.assertEqual(p.read(self.directory/"status.json")["state"], "first-pass-finished")

    async def test_skip_revisit_restart_keeps_partial_attempt_unknown(self):
        record, key, roster, payloads = await self.skip_revisit_fixture()
        prior = p.Collection(roster, self.directory, record, [key], None)
        slot = roster[-3]
        identity = slot["call_id"] + ".1"
        files = prior.files(identity)
        files["request"].write_bytes(prior.payloads[slot["call_id"]])
        p.write(files["start.json"], dict(attempt_id=identity, attempt=1, trial_id=slot["call_id"],
                                         started=p.time.time(), account="shared", alias="legacy",
                                         payload_sha256=slot["payload_sha256"], skip_revisit=True))
        seen = []
        async def transport(body, _):
            row = payloads[p.sha(body)]
            seen.append(row["call_id"])
            return response(row)
        resumed = p.Collection(roster, self.directory, record, [key], transport)
        await resumed.run()
        self.assertIn(identity, resumed.unresolved)
        self.assertEqual(seen, [row["call_id"] for row in roster[-2:]])
        self.assertFalse(files["finish.json"].exists())
        self.assertFalse(resumed.files(slot["call_id"] + ".2")["request"].exists())

    async def test_skip_revisit_does_not_bypass_auth_or_widespread_failure(self):
        for mode in ("authorization", "widespread"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                self.directory = Path(tmp)
                record, key, roster, _ = await self.skip_revisit_fixture()
                async def transport(*_):
                    if mode == "authorization":
                        return 403, b'{"detail":"Authorization failed"}', None, {}
                    return None, b"", "connection", {}
                runner = p.Collection(roster, self.directory, record, [key], transport)
                await runner.run()
                self.assertTrue(runner.stopped)
                self.assertFalse(list(self.directory.glob("*.3.*")))
                self.assertFalse((self.directory / "first-pass-report.json").exists())



    async def network_clearance_fixture(self):
        record, key, roster, payloads = await self.skip_revisit_fixture()
        added = p.scoring_slots(p.rows(p.RELEASE / "trial_manifest.csv")[1491:1500])
        roster = roster[:-3] + added
        payloads.update({s["payload_sha256"]: s for s in added})
        prior = p.Collection(roster, self.directory, record, [key], None)
        incident = {}
        for slot in added[:4]:
            call = slot["call_id"]
            identity = call + ".1"
            files = prior.files(identity)
            files["request"].write_bytes(prior.payloads[call])
            started, ended = p.time.time(), p.time.time()
            p.write(files["start.json"], dict(attempt_id=identity, attempt=1, trial_id=call,
                                            started=started, account="shared", alias="legacy",
                                            payload_sha256=slot["payload_sha256"], skip_revisit=True))
            files["response"].write_bytes(b"")
            received = dict(http_status=None, transport_error="presend", headers={},
                            latency_seconds=ended-started, ended=ended, response_sha256=p.sha(b""))
            p.write(files["transport.json"], received)
            p.write(files["finish.json"], p.validate(slot, b"", received, prior.stimuli[slot["list_id"]]))
            incident[identity] = {name:p.sha(path.read_bytes()) for name,path in files.items()}
        (self.directory/"skip-revisit-authorization.sha256").write_text(p.sha(json.dumps(record,sort_keys=True).encode()))
        old_status = self.directory/"first-pass-stop-2026-12-03.json"
        p.write(old_status, {"stopped":"Three first-pass failures among ten outcomes"})
        record["network_clearance"] = dict(unattempted_only=True, incident_attempts=incident,
                                           stop_status_sha256=p.sha(old_status.read_bytes()))
        return record, key, roster, payloads

    async def test_network_outage_groups_workers_waits_for_https_and_never_repeats_attempts(self):
        record, key, roster, payloads = await self.network_clearance_fixture()
        pending = roster[-5:]
        seen = []
        release = asyncio.Event()
        probes = iter([404, None, None, 404])
        async def transport(body, _):
            slot = payloads[p.sha(body)]
            seen.append(slot["call_id"])
            if slot in pending[:2]:
                if len(seen) == 2:
                    release.set()
                await release.wait()
                return None, b"", ("presend" if slot == pending[0] else "connection"), {}
            self.assertTrue(runner.probe_history[-1]["reachable"])
            self.assertEqual(len(runner.probe_history[-1]["attempts"]), 2)
            return response(slot)
        runner = p.Collection(roster,self.directory,record,[key],transport,network_probe=lambda:next(probes))
        await runner.run()
        self.assertEqual(seen,[s["call_id"] for s in pending])
        self.assertFalse(runner.stopped)
        self.assertEqual(len(runner.probe_history),4)
        self.assertIn(p.OVERNIGHT_TRIAL + ".1",runner.unknown_outcomes)
        self.assertIn(pending[1]["call_id"] + ".1",runner.unknown_outcomes)
        replay = p.Collection(roster,self.directory,record,[key],None)
        self.assertFalse(replay.replay())
        self.assertEqual(replay.completed,runner.completed)
        self.assertEqual(replay.unresolved,runner.unresolved)
        self.assertFalse(replay.network_pending)

    async def test_restart_with_exhausted_network_probe_budget_sends_nothing(self):
        record, key, roster, _ = await self.network_clearance_fixture()
        for index in range(1,7):
            p.write(self.directory/f"network-probe-{index:06d}.json",
                    dict(sequence=index,tested_unix=p.time.time(),reachable=False,http_status=None,attempts=[]))
        async def forbidden(*_):
            self.fail("Network budget exhausted before scientific dispatch")
        runner = p.Collection(roster,self.directory,record,[key],forbidden,network_probe=lambda:self.fail("Extra probe"))
        await runner.run()
        self.assertIn("six probes",runner.stopped)
        self.assertEqual(len(runner.probe_history),6)

    async def test_network_gate_stops_on_http_429_without_another_probe(self):
        record, key, roster, _ = await self.network_clearance_fixture()
        async def forbidden(*_):
            self.fail("Rate-limited connectivity check authorized a scientific request")
        runner = p.Collection(roster,self.directory,record,[key],forbidden,network_probe=lambda:429)
        await runner.run()
        self.assertIn("429",runner.stopped)
        self.assertEqual(len(runner.probe_history),1)
        resumed = p.Collection(roster,self.directory,record,[key],forbidden,
                               network_probe=lambda:self.fail("Rate limit must survive restart"))
        await resumed.run()
        self.assertIn("Archived probe restriction",resumed.stopped)



    async def provider_clearance_fixture(self):
        record, key, roster, _ = await self.network_clearance_fixture()
        new = p.scoring_slots(p.rows(p.RELEASE / "trial_manifest.csv")[1617:1619])
        roster = roster[:-5] + new
        prior = p.Collection(roster, self.directory, record, [key], None)
        slot = new[0]
        identity = slot["call_id"] + ".1"
        files = prior.files(identity)
        files["request"].write_bytes(prior.payloads[slot["call_id"]])
        start, ended = p.time.time(), p.time.time()
        p.write(files["start.json"], dict(attempt_id=identity, attempt=1, trial_id=slot["call_id"],
                                        started=start, account="shared", alias="legacy",
                                        payload_sha256=slot["payload_sha256"], skip_revisit=True,
                                        network_recovery=True))
        raw = b'{"status":429,"title":"Too Many Requests"}'
        files["response"].write_bytes(raw)
        received = dict(http_status=429, transport_error=None, headers={},
                        latency_seconds=ended-start, ended=ended, response_sha256=p.sha(raw))
        p.write(files["transport.json"], received)
        p.write(files["finish.json"], p.validate(slot, raw, received, prior.stimuli[slot["list_id"]]))
        (self.directory/"network-clearance-authorization.sha256").write_text(
            p.sha(json.dumps(record,sort_keys=True).encode()))
        snapshot = self.directory/"first-pass-rate-limit-stop-1618.json"
        p.write(snapshot, {"stopped":identity + ": retryable_failure"})
        record["provider_clearance"] = dict(access_confirmed=True, unattempted_only_authorized=True,
            evidence="synthetic account confirmation", concurrency=1, spacing_seconds=15,
            requests_per_minute=3, not_before_unix=int(ended)+900,
            stop_status_sha256=p.sha(snapshot.read_bytes()),
            attempt_artifacts={name:p.sha(path.read_bytes()) for name,path in files.items()})
        return record,key,roster,new

    async def test_provider_clearance_waits_for_cooldown_and_only_dispatches_unattempted(self):
        record,key,roster,new = await self.provider_clearance_fixture()
        async def forbidden(*_):
            self.fail("Dispatched before cooldown")
        early = p.Collection(roster,self.directory,record,[key],forbidden,
                            network_probe=lambda:self.fail("Probed before cooldown"))
        await early.run()
        self.assertIn("cooldown",early.stopped)
        self.clock=itertools.count(record["provider_clearance"]["not_before_unix"]+5,10)
        seen=[]
        async def transport(body,_):
            seen.append(p.sha(body))
            return response(new[1])
        runner = p.Collection(roster,self.directory,record,[key],transport,network_probe=lambda:404)
        await runner.run()
        self.assertEqual(runner.concurrency,1)
        self.assertEqual(runner.dispatch_policy["spacing_seconds"],15)
        self.assertEqual(runner.dispatch_policy["requests_per_minute"],3)
        self.assertEqual(seen,[new[1]["payload_sha256"]])
        self.assertIn(p.RATE_LIMIT_TRIAL+".1",runner.unresolved)
        self.assertFalse(runner.files(p.RATE_LIMIT_TRIAL+".2")["start.json"].exists())
        self.assertEqual(runner.record["attempts"],3709)

    async def test_provider_clearance_refuses_missing_confirmation_and_early_restart_timestamp(self):
        record,key,roster,_ = await self.provider_clearance_fixture()
        record["provider_clearance"]["access_confirmed"]=False
        with self.assertRaisesRegex(p.Blocked,"Provider access"):
            p.plan(record,1,keys=[key])
        record["provider_clearance"]["access_confirmed"]=True
        record["provider_clearance"]["not_before_unix"]-=1
        runner = p.Collection(roster,self.directory,record,[key],None)
        with self.assertRaisesRegex(p.Blocked,"minimum cooldown"):
            runner.replay()



    async def test_reported_support_allows_only_unattempted_resume_and_stops_on_new_429(self):
        record,key,roster,new = await self.provider_clearance_fixture()
        clearance=record["provider_clearance"]
        clearance.update(access_confirmed=False,reported_support_resume=True,
                         evidence="synthetic user-reported permission, no independently verified limits")
        clearance["unattempted_only_authorized"]=False
        with self.assertRaisesRegex(p.Blocked,"Provider access"):
            p.plan(record,1,keys=[key])
        clearance["unattempted_only_authorized"]=True
        self.clock=itertools.count(clearance["not_before_unix"]+5,10)
        seen=[]
        async def transport(body,_):
            seen.append(p.sha(body))
            return 429, b'{"status":429,"title":"Too Many Requests"}', None, {}
        runner=p.Collection(roster,self.directory,record,[key],transport,network_probe=lambda:404)
        await runner.run()
        self.assertEqual(seen,[new[1]["payload_sha256"]])
        self.assertIn(new[1]["call_id"]+".1",runner.stopped)
        self.assertEqual(runner.unresolved & {p.RATE_LIMIT_TRIAL+".1",new[1]["call_id"]+".1"},
                         {p.RATE_LIMIT_TRIAL+".1",new[1]["call_id"]+".1"})
        self.assertFalse(runner.files(p.RATE_LIMIT_TRIAL+".2")["start.json"].exists())



    def test_bounded_429_honors_longer_wait_and_stops_on_repeat(self):
        runner = self.collector(None)
        runner.bounded_429 = {"minimum_seconds":120}
        result = {"classification":"retryable_failure"}
        def reject(identity, ended, header=None):
            headers = {"retry-after":header} if header is not None else {}
            start = dict(attempt_id=identity, trial_id=identity.rsplit(".",1)[0],
                         payload_sha256="synthetic", skip_revisit=True, bounded_429=True)
            return runner.cooldown_429(start,result,dict(http_status=429,transport_error=None,
                                                        ended=ended,headers=headers),b"{}")
        self.assertTrue(reject("one.1",100,"220"))
        self.assertEqual(runner.provider_cooldown_until,320)
        self.assertEqual(runner.unresolved,{"one.1"})
        self.assertTrue(reject("two.1",330))
        self.assertEqual(runner.provider_cooldown_until,320)
        self.assertIn("Repeated HTTP 429",runner.stopped)
        self.assertEqual(runner.unresolved,{"one.1","two.1"})

    def test_bounded_429_minimum_and_quota_guard(self):
        runner = self.collector(None)
        runner.bounded_429 = {"minimum_seconds":120}
        start = dict(attempt_id="one.1",trial_id="one",payload_sha256="synthetic",
                     skip_revisit=True,bounded_429=True)
        received = dict(http_status=429,transport_error=None,ended=100,headers={})
        self.assertFalse(runner.cooldown_429(start,{"classification":"quota_or_billing_signal"},
                                             received,b'{"error":"credits exhausted"}'))
        self.assertIsNone(runner.cooldown_attempt)
        self.assertTrue(runner.cooldown_429(start,{"classification":"retryable_failure"},received,b"{}"))
        self.assertEqual(runner.pause_until,220)

    async def test_network_clearance_without_429_cooldown(self):
        record, key, roster, new = await self.provider_clearance_fixture()
        (self.directory / "provider-clearance-authorization.sha256").write_text(
            p.sha(json.dumps(record, sort_keys=True).encode()))
        stop = self.directory / "first-pass-reachability-stop-2026-12-03.json"
        p.write(stop, {"stopped": "NVIDIA HTTPS reachability did not recover within six probes"})
        probes = {}
        for sequence in range(1, 7):
            path = self.directory / f"network-probe-{sequence:06d}.json"
            p.write(path, dict(sequence=sequence, tested_unix=sequence, attempts=[],
                               reachable=False, http_status=None))
            probes[path.name] = p.sha(path.read_bytes())
        record["reachability_resume"] = dict(unattempted_only_authorized=True,
            last_probe_sequence=6, stop_status_sha256=p.sha(stop.read_bytes()),
            probe_sha256=probes)
        self.clock = itertools.count(record["provider_clearance"]["not_before_unix"] + 5, 10)
        sent = []
        async def transport(body, _):
            sent.append(p.sha(body))
            return 429, b'{"status":429,"title":"Too Many Requests"}', None, {}
        runner = p.Collection(roster, self.directory, record, [key], transport,
                              network_probe=lambda: 404)
        await runner.run()
        self.assertEqual(runner.probe_start_index, 6)
        self.assertIsNone(runner.bounded_429)
        self.assertEqual(sent, [new[1]["payload_sha256"]])
        self.assertIn("retryable_failure", runner.stopped)
        self.assertIsNone(runner.cooldown_attempt)
        self.assertIn(p.RATE_LIMIT_TRIAL + ".1", runner.unresolved)
        self.assertFalse(runner.files(p.RATE_LIMIT_TRIAL + ".2")["start.json"].exists())

    def test_exponential_429_stops_on_third_and_reconstructs_deadlines(self):
        policy = dict(exponential_backoff=True, minimum_seconds=120)
        result = {"classification": "retryable_failure"}
        deadlines = []
        for _ in range(2):
            runner = self.collector(None)
            runner.bounded_429 = policy
            waits = []
            for i, slot in enumerate(SLOTS[:3]):
                start = dict(attempt_id=slot["call_id"] + ".1", trial_id=slot["call_id"],
                             started=1000 + i * 300, payload_sha256=slot["payload_sha256"],
                             skip_revisit=True, bounded_429=True)
                ended = start["started"] + 1
                headers = {} if i != 1 else {"retry-after": "600"}
                received = dict(ended=ended, http_status=429, transport_error=None, headers=headers)
                self.assertTrue(runner.cooldown_429(start, result, received, b"{}"))
                waits.append(runner.provider_cooldown_until)
                self.assertIn(start["attempt_id"], runner.unresolved)
            self.assertTrue(1121 <= waits[0] <= 1133)
            self.assertEqual(waits[1], 1901)
            self.assertEqual(waits[2], waits[1])
            self.assertIn("manual review", runner.stopped)
            self.assertEqual(runner.rate_limit_streak, 3)
            deadlines.append(waits)
        self.assertEqual(*deadlines)
        self.assertEqual(p.rate_limit_wait(120, 5, start), 1800)
        for streak, base in ((1, 120), (2, 240), (3, 480), (4, 960)):
            self.assertTrue(base <= p.rate_limit_wait(120, streak, start) <= base + 30)

    async def test_bounded_429_replay_restores_shared_deadline_without_retrying_slot(self):
        record,key,roster,new = await self.provider_clearance_fixture()
        parent = p.sha(json.dumps(record,sort_keys=True).encode())
        (self.directory/"provider-clearance-authorization.sha256").write_text(parent)
        unavailable = record.get("bounded_429")
        self.assertIsNone(unavailable)
        record["bounded_429"] = dict(owner_authorized=True,minimum_seconds=120,one_cooldown_only=True)
        pending = new[1]
        archived = p.Collection(roster,self.directory,record,[key],None)
        identity = pending["call_id"]+".1"
        files = archived.files(identity)
        files["request"].write_bytes(archived.payloads[pending["call_id"]])
        started,ended = p.time.time(),p.time.time()
        p.write(files["start.json"],dict(attempt_id=identity,attempt=1,trial_id=pending["call_id"],
                                         started=started,account="shared",alias="legacy",
                                         payload_sha256=pending["payload_sha256"],skip_revisit=True,
                                         network_recovery=True,bounded_429=True))
        raw=b'{"status":429,"title":"Too Many Requests"}'
        files["response"].write_bytes(raw)
        received=dict(http_status=429,transport_error=None,headers={"retry-after":"180"},
                      latency_seconds=ended-started,ended=ended,response_sha256=p.sha(raw))
        p.write(files["transport.json"],received)
        p.write(files["finish.json"],p.validate(pending,raw,received,archived.stimuli[pending["list_id"]]))
        resumed=p.Collection(roster,self.directory,record,[key],None)
        self.assertFalse(resumed.replay())
        self.assertEqual(resumed.pause_until,ended+180)
        self.assertEqual(resumed.concurrency,1)
        self.assertEqual(resumed.accounts["shared"]["spacing_seconds"],15)
        self.assertIn(identity,resumed.unresolved)
        self.assertFalse(resumed.files(pending["call_id"]+".2")["request"].exists())



class ExposureExceptionTests(unittest.TestCase):
    keys = [*KEYS, "nvapi-" + "C" * 20]

    def record(self):
        limits = dict(attempts=3709, input=955851576, output=261304,
                      concurrency=2, spacing_seconds=5)
        record = authorization(count=3, accounts={"shared": dict(limits)}, retries=11, **limits)
        record["credential_exposure_exception"] = dict(
            account_owner="Synthetic owner", ownership_basis="self_attested",
            owner_authorizes_use=True, owner_accepts_exposure_risk=True,
            ordered_credential_sha256=[p.sha(key.encode()) for key in self.keys],
        )
        for item in record["credentials"]:
            item.update(source="collaborator", not_exposed=False)
        return record

    def test_accepts_explicit_attestation_without_changing_exposure(self):
        record = self.record()
        assignments, accounts, concurrency = p.plan(record, 3, keys=self.keys)
        self.assertEqual(set(accounts), {"shared"})
        self.assertEqual(concurrency, 2)
        self.assertTrue(all(item["not_exposed"] is False for item in assignments))

    def test_requires_exception_and_both_owner_attestations(self):
        for field in ("account_owner", "ownership_basis", "owner_authorizes_use", "owner_accepts_exposure_risk"):
            with self.subTest(field=field):
                record = self.record()
                del record["credential_exposure_exception"][field]
                with self.assertRaisesRegex(p.Blocked, "attestation required"):
                    p.plan(record, 3, keys=self.keys)
        record = self.record()
        del record["credential_exposure_exception"]
        with self.assertRaises(p.Blocked):
            p.plan(record, 3, keys=self.keys)

    def test_binds_credentials_and_order(self):
        for keys in (None, self.keys[::-1], [*self.keys[:2], "nvapi-" + "D" * 20]):
            with self.subTest(reordered_or_replaced=keys is not None):
                with self.assertRaisesRegex(p.Blocked, "assignment order"):
                    p.plan(self.record(), 3, keys=keys)

    def test_rejects_changed_ceiling_spacing_and_account_claims(self):
        for field, value in (("attempts", 3710), ("input", 955851577), ("output", 261305),
                             ("spacing_seconds", 4), ("concurrency", 3), ("retries", 0),
                             ("estimated_cost_warning_usd", 101), ("billing_risk_accepted", False),
                             ("verified_account_limits", True)):
            with self.subTest(field=field):
                record = self.record()
                record[field] = value
                with self.assertRaises(p.Blocked):
                    p.plan(record, 3, keys=self.keys)
        record = self.record()
        record["accounts"]["shared"]["spacing_seconds"] = 6
        with self.assertRaises(p.Blocked):
            p.plan(record, 3, keys=self.keys)

    def test_exception_attestation_requires_private_regular_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "authorization.json"
            path.write_text(json.dumps(self.record()))
            path.chmod(0o644)
            with self.assertRaisesRegex(p.Blocked, "owner-only"):
                p.read_authorization(path)
            path.chmod(0o600)
            p.plan(p.read_authorization(path), 3, keys=self.keys)
            link = Path(tmp) / "link.json"
            link.symlink_to(path)
            with self.assertRaises(OSError):
                p.read_authorization(link)


if __name__ == "__main__":
    unittest.main()
