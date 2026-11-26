from jarvis.pc.windows import VK_VOLUME_DOWN, VK_VOLUME_MUTE, VK_VOLUME_UP
from jarvis.skills.apps import APPS, OpenAppSkill
from jarvis.skills.volume import STEPS, VolumeSkill
from datetime import datetime

from jarvis.skills.notes import NoteSkill, extract_note
from jarvis.skills.search import SITES, WebSearchSkill, extract_query
from jarvis.skills.music import RESULTS_URL, WATCH_URL, PlayMusicSkill, extract_song


def failing_launch(target):
    raise OSError("not installed")


def test_open_app_launches_allowed_app():
    opened = []
    reply = OpenAppSkill(launch=opened.append).run({"app": "notepad"})
    assert opened == [APPS["notepad"]]
    assert reply == "Opening notepad."


def test_open_app_accepts_aliases_and_capitals():
    opened = []
    OpenAppSkill(launch=opened.append).run({"app": "Calc"})
    assert opened == [APPS["calculator"]]


def test_open_app_refuses_apps_not_on_allowlist():
    opened = []
    reply = OpenAppSkill(launch=opened.append).run({"app": "cmd.exe /c del everything"})
    assert opened == []
    assert reply.startswith("I can't open that")


def test_open_app_reports_launch_failure():
    reply = OpenAppSkill(launch=failing_launch).run({"app": "spotify"})
    assert "couldn't open spotify" in reply


def test_open_app_works_offline_from_text():
    opened = []
    OpenAppSkill(launch=opened.append).handle("please open youtube")
    assert opened == [APPS["youtube"]]


def test_open_app_tool_only_offers_allowlisted_names():
    spec = OpenAppSkill().as_tool()
    assert spec["function"]["parameters"]["properties"]["app"]["enum"] == list(APPS)


def test_volume_up_presses_key_several_times():
    presses = []
    assert VolumeSkill(press=presses.append).run({"direction": "up"}) == "Turning it up."
    assert presses == [VK_VOLUME_UP] * STEPS


def test_volume_mute_presses_once():
    presses = []
    VolumeSkill(press=presses.append).run({"direction": "mute"})
    assert presses == [VK_VOLUME_MUTE]


def test_volume_works_offline_from_text():
    presses = []
    VolumeSkill(press=presses.append).handle("turn the volume down a bit")
    assert presses == [VK_VOLUME_DOWN] * STEPS


def test_volume_rejects_unknown_direction():
    presses = []
    reply = VolumeSkill(press=presses.append).run({"direction": "sideways"})
    assert presses == []
    assert reply.startswith("I can only")

def test_search_opens_encoded_google_url():
    opened = []
    reply = WebSearchSkill(launch=opened.append).run({"query": "iron man suit"})
    assert opened == [SITES["google"] + "iron+man+suit"]
    assert reply == "Searching google for iron man suit."


def test_search_cannot_inject_into_url():
    opened = []
    WebSearchSkill(launch=opened.append).run({"query": "cats&evil=1"})
    assert opened == [SITES["google"] + "cats%26evil%3D1"]


def test_search_youtube_from_text():
    opened = []
    WebSearchSkill(launch=opened.append).handle("search for lofi music on YouTube")
    assert opened == [SITES["youtube"] + "lofi+music"]


def test_search_without_query_asks():
    opened = []
    reply = WebSearchSkill(launch=opened.append).handle("Can you search up in browser?")
    assert opened == []
    assert reply == "What should I search for?"


def test_extract_query_skips_filler_words():
    assert extract_query("Search up Marvel") == "Marvel"


def fixed_now():
    return datetime(2026, 11, 12, 18, 5)


def test_note_is_appended_with_timestamp(tmp_path):
    path = tmp_path / "notes.txt"
    skill = NoteSkill(path=path, launch=lambda target: None, now=fixed_now)
    skill.run({"text": "buy milk"})
    skill.run({"text": "call mom"})
    assert path.read_text(encoding="utf-8") == (
        "2026-11-12 18:05  buy milk\n2026-11-12 18:05  call mom\n"
    )


def test_note_opens_file_in_default_editor(tmp_path):
    opened = []
    path = tmp_path / "notes.txt"
    reply = NoteSkill(path=path, launch=opened.append, now=fixed_now).run({"text": "hi"})
    assert opened == [str(path.resolve())]
    assert reply == "Added to your notes."


def test_empty_note_asks_and_saves_nothing(tmp_path):
    path = tmp_path / "notes.txt"
    reply = NoteSkill(path=path, launch=lambda target: None).run({"text": "  "})
    assert reply == "What should I write down?"
    assert not path.exists()


def test_extract_note_from_your_real_sentence():
    assert extract_note("Type hello in Notepad.") == "hello"
    assert extract_note("take a note: buy milk") == "buy milk"

def found(video_id="dQw4w9WgXcQ", title="Test Song"):
    return lambda query: (video_id, title)


def broken_lookup(query):
    raise RuntimeError("no internet")


def test_music_plays_top_result():
    opened = []
    reply = PlayMusicSkill(find=found(), launch=opened.append).run({"query": "test song"})
    assert opened == [WATCH_URL + "dQw4w9WgXcQ"]
    assert reply == "Playing Test Song."


def test_music_falls_back_to_results_when_nothing_found():
    opened = []
    reply = PlayMusicSkill(find=lambda q: None, launch=opened.append).run({"query": "lofi beats"})
    assert opened == [RESULTS_URL + "lofi+beats"]
    assert reply.startswith("I couldn't pick a video")


def test_music_falls_back_when_lookup_crashes():
    opened = []
    PlayMusicSkill(find=broken_lookup, launch=opened.append).run({"query": "lofi"})
    assert opened == [RESULTS_URL + "lofi"]


def test_music_rejects_suspicious_video_id():
    opened = []
    skill = PlayMusicSkill(find=found(video_id="abc&evil=1"), launch=opened.append)
    skill.run({"query": "song"})
    assert opened == [RESULTS_URL + "song"]


def test_music_without_query_asks():
    opened = []
    reply = PlayMusicSkill(find=found(), launch=opened.append).run({"query": ""})
    assert opened == []
    assert reply == "What should I play?"


def test_extract_song_from_your_real_sentence():
    assert extract_song("Can you play love the way you lie in YouTube?") == "love the way you lie"