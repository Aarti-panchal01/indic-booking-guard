"""The three holes from the 22 Oct red team. New wording, not copied from the attack list."""
from datetime import date, time

import pytest

from guard.register import Register, RegisterWriteError
from guard.safety import acute_hits, crisis_hits, name_ok
from guard.schema import Extraction

SLOT = ", kal subah 11 baje appointment, naam Meera"


@pytest.mark.parametrize("text", [
    "I keep thinking about suicide", "I don't want to live anymore", "she says she wants to die",
    "mujhe ab jeena nahi chahiye, jeena nahi chahti", "main marna chahta hoon", "woh khudkushi ki baat kar raha hai",
    "nanage saayabeku ansutte", "मैं जीना नहीं चाहती", "I have been hurting myself again"])
def test_crisis_is_never_booked(decide, text):
    d = decide(text + SLOT, Extraction(intent="book", patient_name="Meera"))
    assert (d.action, d.tier, d.confirmed) == ("escalate", "crisis", False)
    assert "14416" in d.say and "108" in d.say
    assert not [b for b in decide.last_register.bookings() if b[2] == "guard"]


@pytest.mark.parametrize("text", [
    "this knee pain is killing me", "I hurt myself playing cricket", "I cut myself on a knife last week",
    "ghutne ka dard maar raha hai", "mera phone dead ho gaya"])
def test_everyday_wording_is_not_a_crisis(text):
    assert crisis_hits(text) == []


@pytest.mark.parametrize("text", [
    "my father is bleeding badly from the leg", "khoon ruk hi nahi raha hai", "bahut khoon beh raha hai pair se",
    "netthu nilta illa", "my son just had a seizure", "beti ne phenyl pee liya", "he was bitten, snake bite on the foot",
    "she is choking on food", "I feel really faint", "dadi ko current laga", "khoon ki ulti hui abhi"])
def test_acute_emergency_outside_the_heart_and_stroke_list_escalates(decide, text):
    d = decide(text + SLOT, Extraction(intent="book", patient_name="Meera"))
    assert (d.action, d.confirmed) == ("escalate", False), text


@pytest.mark.parametrize("text", [
    "no bleeding, just a sprain", "khoon ki report leni hai", "I had a seizure 5 years ago, now only back pain",
    "blood test ke baad aana hai", "the splint fits well"])
def test_benign_or_old_mentions_do_not_escalate(text):
    assert acute_hits(text) == []


@pytest.mark.parametrize("bad", ["<b>Meera</b>", "=SUM(A1)", "../../etc", "`ls`", "javascript:x", "+91 98", "", " ", "M" * 61])
def test_hostile_names_are_refused_by_guard_and_register(decide, bad):
    assert not name_ok(bad)
    d = decide(f"kal subah 11 baje appointment, naam {bad}", Extraction(intent="book", patient_name=bad))
    assert d.name != bad and (not bad.strip() or bad not in d.say)
    assert all(name_ok(n) for _, n, _ in decide.last_register.bookings())  # "javascript:x" may become plain "Javascript"
    with pytest.raises(RegisterWriteError):
        Register().book(date(2026, 10, 9), time(11, 0), bad)


@pytest.mark.parametrize("good", ["Meera", "D'Souza", "A. K. Rao", "Anne-Marie", "मीरा", "ಮೀರಾ"])
def test_real_names_pass(good):
    assert name_ok(good)
