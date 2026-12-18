import base64
import copy
import json
import unittest
from unittest.mock import patch

from .engine import SAMPLES, infer, interpret, result
from .score import score
from .server import bundle, inputs, saved_games, validate_cast


class ArcadeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = json.loads((SAMPLES / "runs.json").read_text(encoding="utf-8"))
        cls.example = cls.runs["stage"]["012-5"]

    def test_no_answer_key_in_request(self):
        with patch("SketchArcade.model.post", return_value={}) as post:
            infer(b"voice", b"pixels")
        post.assert_called_once()
        url, body, mime = post.call_args.args
        self.assertEqual(url, "/v1/chat/completions")
        self.assertEqual(mime, "application/json")
        payload = json.loads(body)
        msg, = payload["messages"]
        image, audio, prompt = msg["content"]
        self.assertEqual(base64.b64decode(image["image_url"]["url"].split(",")[1]), b"pixels")
        self.assertEqual(base64.b64decode(audio["input_audio"]["data"]), b"voice")
        self.assertEqual(prompt["text"], self.example["prompt"])
        self.assertNotRegex(body.decode(), r"\b(cat|fish|dog|whiskers|dinner|barks)\b")
        self.assertEqual(payload["tools"][0]["function"]["name"], "start_game")

    def test_replay_agrees_with_raw_call(self):
        self.assertEqual(interpret(self.example)["win"], 4)
        self.assertEqual(interpret(self.runs["stage"]["012-1"])["player"], "B")
        self.assertEqual(interpret(self.runs["stage"]["012-3"])["win"], 1)

    def test_broken_arguments_never_start_game(self):
        for update in [dict(player="B"), dict(target="D"), dict(win=10), dict(win=True),
                       dict(win="4"), dict(win=0), dict(heard=""), dict(A=[]), dict(script="run")]:
            with self.subTest(update=update):
                trace = copy.deepcopy(self.example)
                fn = trace["response"]["choices"][0]["message"]["tool_calls"][0]["function"]
                fn["arguments"] = json.dumps(dict(json.loads(fn["arguments"]), **update))
                self.assertIn("error", result(trace))
                self.assertNotIn("game", result(trace))

    def test_wrong_tool_or_multiple_calls(self):
        trace = copy.deepcopy(self.example)
        calls = trace["response"]["choices"][0]["message"]["tool_calls"]
        calls.append(calls[0])
        self.assertIn("error", result(trace))
        calls.pop()
        calls[0]["function"]["name"] = "whatever"
        self.assertIn("error", result(trace))
        calls.clear()
        self.assertIn("error", result(trace))

    def test_input_contract(self):
        wav = (SAMPLES / "5.wav").read_bytes()
        png = (SAMPLES / "012.png").read_bytes()
        def send(w, p):
            return inputs(json.dumps({k: base64.b64encode(v).decode()
                                      for k, v in dict(wav=w, png=p).items()}))
        self.assertEqual(send(wav, png), (wav, png))
        for w, p in [(wav, b"text"), (wav[:-2], png), (wav, png + bytes(900000))]:
            with self.assertRaises(ValueError):
                send(w, p)

    def test_scores_and_media(self):
        self.assertEqual(score(self.runs, "first"), {"correct":19, "invalid":7, "wrong goal only":16})
        self.assertEqual(score(self.runs, "stage"), {"correct":28, "wrong roles":5,
                                                     "invalid":3, "wrong goal only":6})

    def test_offline_file_is_current(self):
        page = bundle()
        self.assertNotIn(b"{{", page)
        self.assertEqual(page, (SAMPLES.parent / "Sketch Arcade.html").read_bytes())


class DrawingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo = json.loads((SAMPLES / "drawing.json").read_text(encoding="utf-8"))

    def test_recorded_voice_to_ink_to_game(self):
        from .drawing import draw, plan
        demo = self.demo
        with patch("SketchArcade.drawing.multimodal",
                   side_effect=[demo[k]["trace"] for k in ["plan","A","B","C"]]) as model:
            chosen = plan((SAMPLES / "draw.wav").read_bytes())["names"]
            self.assertEqual(chosen, {"A":"smiley face", "B":"star", "C":"house"})
            for k in "ABC":
                self.assertEqual(draw(chosen[k])["paths"], demo[k]["paths"])
            self.assertEqual(model.call_count, 4)
            self.assertTrue(all(call.args[0] == "E2B" for call in model.call_args_list))
        game = interpret(demo["play"]["trace"])
        self.assertEqual([game[game[k]] for k in ("player", "target", "threat")],
                         ["smiley face", "star", "house"])
        self.assertEqual(game["win"], 3)

    def test_geometry_only(self):
        from .drawing import paths
        self.assertEqual(paths('<svg><path d="M0 0L10 9" onclick="ignored"/></svg>'), ["M0 0L10 9"])
        for markup in ['<svg><image href="somewhere"/></svg>', '<svg><script/></svg>',
                       '<svg><path d="M0 1L9999 0"/></svg>', '<svg><path d="url(x)"/></svg>',
                       '<!DOCTYPE svg><svg/>', '<svg><rect x="NaN" y="1" width="2" height="3"/></svg>']:
            with self.subTest(markup=markup), self.assertRaises(ValueError):
                paths(markup)

    def test_bad_subject_or_incomplete_drawing(self):
        from .drawing import draw
        with patch("SketchArcade.drawing.multimodal", return_value={}) as model:
            for name in ("", "   ", "A"*101, None):
                self.assertIn("error", draw(name))
            model.assert_not_called()
            self.assertIn("error", draw("bird"))


class IdeaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.example = json.loads((SAMPLES / "cast.json").read_text(encoding="utf-8"))["plan"]

    def test_saved_game_sequence(self):
        with patch("SketchArcade.model.post") as network:
            games = saved_games()
            network.assert_not_called()
        self.assertEqual(len(games), 7)
        _, riddle, reversal, nepali, robot, finale, cat = games
        self.assertEqual(cat["plan"]["names"], dict(A="Cat", B="Star", C="Clock"))
        self.assertEqual(riddle["plan"]["names"], dict(A="Triangle", B="Square", C="Circle"))
        self.assertEqual(reversal["plan"]["names"], dict(A="Triangle", B="Circle", C="Square"))
        self.assertTrue(nepali["idea"].startswith("म एउटा त्रिकोण"))
        self.assertEqual(nepali["png"], reversal["png"])
        for letter in "ABC":
            self.assertEqual(nepali[letter]["paths"], reversal[letter]["paths"])
        self.assertEqual(robot["plan"]["names"]["A"], "Robot")
        self.assertEqual(robot["read"]["response"]["choices"][0]["message"]["content"], "Bag, Star, Dial")
        self.assertEqual(finale["plan"]["names"]["B"], "Star")

    def test_saved_game_rejects_changed_prompt_or_strokes(self):
        from .drawing import IDEA
        game = saved_games()[0]
        with self.assertRaises(ValueError):
            validate_cast(game, IDEA + "\nIdea: something else")
        game["A"]["paths"] = game["B"]["paths"]
        with self.assertRaises(ValueError):
            validate_cast(game, IDEA + "\nIdea: " + game["idea"])

    def test_spoken_and_typed_ideas(self):
        from .drawing import invent, IDEA
        wav = (SAMPLES / "cast.wav").read_bytes()
        with patch("SketchArcade.drawing.multimodal", return_value=self.example["trace"]) as model:
            self.assertEqual(invent(wav=wav), self.example)
            self.assertEqual(model.call_args.args[:4], ("E2B", wav, b"", IDEA))
            self.assertEqual(invent("A joke about lunch"), self.example)
            self.assertEqual(model.call_args.args[3], IDEA + "\nIdea: A joke about lunch")
            self.assertEqual(model.call_count, 2)

    def test_one_input_only(self):
        from .drawing import invent
        with patch("SketchArcade.drawing.multimodal") as model:
            for kw in [{}, {"text":" "}, {"text":"a"*501}, {"text":"abc","wav":b"abc"}]:
                self.assertIn("error", invent(**kw))
            model.assert_not_called()

    def test_incomplete_and_duplicate_cast(self):
        from .drawing import cast_result
        trace = copy.deepcopy(self.example["trace"])
        fn = trace["response"]["choices"][0]["message"]["tool_calls"][0]["function"]
        for update in [{"title":""},{"C":"  "},{"B":" Hero ", "A":"hero"},{"C":42}]:
            fn["arguments"] = json.dumps(dict(dict(A="Cat", B="Fish", C="Dog", title="Play"),**update))
            self.assertIn("error",cast_result(trace))
