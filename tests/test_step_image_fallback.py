import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "wechat-article-publisher"
SKILL_PATH = SKILL_ROOT / "SKILL.md"
README_PATH = ROOT / "README.md"
REFERENCES = SKILL_ROOT / "references"
THEMES_PATH = REFERENCES / "themes.md"
RESEARCH_PATH = REFERENCES / "deep-research-protocol.md"
LOGIC_PATH = REFERENCES / "personal-logic-model.md"
PUBLISHING_PATH = REFERENCES / "publishing-pipeline.md"
STEP_SCRIPT_PATH = SKILL_ROOT / "scripts" / "generate_step_image.py"
EXTRACT_SCRIPT_PATH = SKILL_ROOT / "scripts" / "extract_personal_transcripts.py"


def load_script(name, path):
    assert path.exists(), f"Missing script: {path}"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class StepImageFallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_script("generate_step_image", STEP_SCRIPT_PATH)

    def test_step_helper_uses_step_plan_defaults(self):
        payload = self.module.build_generation_payload(
            prompt="为公众号文章生成一张中文可读的信息图",
            mode="body",
            seed=1,
        )

        self.assertEqual(
            self.module.DEFAULT_BASE_URL,
            "https://api.stepfun.com/step_plan/v1",
        )
        self.assertEqual(payload["model"], "step-image-edit-2")
        self.assertEqual(payload["response_format"], "b64_json")
        self.assertEqual(payload["cfg_scale"], 1.0)
        self.assertEqual(payload["steps"], 8)
        self.assertEqual(payload["seed"], 1)
        self.assertIs(payload["text_mode"], True)

    def test_step_helper_selects_safe_default_sizes(self):
        body_payload = self.module.build_generation_payload(
            prompt="正文配图，中文标签清晰",
            mode="body",
        )
        cover_payload = self.module.build_generation_payload(
            prompt="公众号封面，主标题清晰",
            mode="cover",
        )

        self.assertEqual(body_payload["size"], "896x1184")
        self.assertEqual(cover_payload["size"], "768x1360")

    def test_publishing_docs_define_stepfun_as_secondary_model(self):
        publishing_text = PUBLISHING_PATH.read_text(encoding="utf-8")
        readme_text = README_PATH.read_text(encoding="utf-8")

        for text in (publishing_text, readme_text):
            self.assertIn("step-image-edit-2", text)
            self.assertIn("STEP_API_KEY", text)

        self.assertIn("https://api.stepfun.com/step_plan/v1", publishing_text)
        self.assertIn("gpt-image-2 → StepFun step-image-edit-2 → HTML/Playwright", readme_text)

    def test_step_helper_explains_first_use_api_key_setup(self):
        message = self.module.build_api_key_guidance("STEP_API_KEY")

        self.assertIn("STEP_API_KEY", message)
        self.assertIn("Step Plan", message)
        self.assertIn("https://api.stepfun.com/step_plan/v1", message)
        self.assertIn("export STEP_API_KEY", message)
        self.assertIn("--check-env", message)


class SkillWorkflowContractTests(unittest.TestCase):
    def test_skill_routes_resources_by_stage(self):
        skill_text = SKILL_PATH.read_text(encoding="utf-8")

        for resource in (
            "references/style-guide.md",
            "references/personal-logic-model.md",
            "references/deep-research-protocol.md",
            "references/themes.md",
            "references/publishing-pipeline.md",
        ):
            self.assertIn(resource, skill_text)

        self.assertIn("不要在大纲或正文阶段提前加载视觉与发布工程细节", skill_text)

    def test_skill_enforces_outline_research_and_publish_gates(self):
        skill_text = SKILL_PATH.read_text(encoding="utf-8")

        for phrase in (
            "四阶段、三道门禁",
            "大纲未确认时，不写正文，不生图，不创建公众号草稿",
            "初稿不直接交付",
            "强制执行成稿后 Deep Research",
            "研究增强稿待审核",
            "只有用户明确说“确认完稿”",
        ):
            self.assertIn(phrase, skill_text)

    def test_skill_protects_user_authorship_and_reasoning(self):
        skill_text = SKILL_PATH.read_text(encoding="utf-8")
        logic_text = LOGIC_PATH.read_text(encoding="utf-8")

        for phrase in (
            "逐字稿定义风格",
            "角色严格隔离",
            "操作指令不入模",
            "写作风格、行文逻辑、思维逻辑和推理逻辑",
        ):
            self.assertIn(phrase, skill_text)

        for phrase in ("机制链", "最强反方", "可证伪信号"):
            self.assertIn(phrase, logic_text)

    def test_research_protocol_is_counterevidence_first(self):
        research_text = RESEARCH_PATH.read_text(encoding="utf-8")

        for phrase in (
            "先审计最可能推翻中心命题的主张",
            "反驳它的直接证据",
            "替代机制",
            "支持、部分支持、证据不足或反驳",
            "市场判断至少寻找两个相互独立的来源",
        ):
            self.assertIn(phrase, research_text)

    def test_publishing_contract_keeps_draft_replacement_safe(self):
        publishing_text = PUBLISHING_PATH.read_text(encoding="utf-8")

        for phrase in (
            "`author` | 空字符串",
            "ensure_ascii=False",
            "动态识别同标题旧草稿",
            "再删除旧草稿",
            "禁止硬编码旧草稿 ID",
            "真实 UTF-8 字符",
        ):
            self.assertIn(phrase, publishing_text)

    def test_readme_summarizes_current_workflow_and_installation(self):
        readme_text = README_PATH.read_text(encoding="utf-8")

        for phrase in (
            "从用户原话学习风格",
            "强制 Deep Research",
            "大纲未确认时不写正文",
            "先创建新草稿，成功后再删除同标题旧稿",
            "wechat-article-publisher-skill/wechat-article-publisher",
        ):
            self.assertIn(phrase, readme_text)


class PersonalTranscriptExtractorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_script("extract_personal_transcripts", EXTRACT_SCRIPT_PATH)

    def test_extracts_get_notes_and_user_dialogue_only(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            get_note = root / "想法.md"
            dialogue_dir = root / "对话逐字稿"
            dialogue_dir.mkdir()
            dialogue = dialogue_dir / "讨论.md"

            get_note.write_text(
                "---\ntitle: 想法\n---\n# 标题\n## 逐字稿\n这是用户的观点。\n",
                encoding="utf-8",
            )
            dialogue.write_text(
                "## 用户原话 1\n这是用户原话。\n\n"
                "## 助手回复\n这是助手补充。\n\n"
                "## 用户原话 2\n这是第二段用户原话。\n",
                encoding="utf-8",
            )

            segments = self.module.extract(root)
            extracted = "\n".join(segment.text for segment in segments)

            self.assertEqual(len(segments), 3)
            self.assertIn("这是用户的观点", extracted)
            self.assertIn("这是用户原话", extracted)
            self.assertIn("这是第二段用户原话", extracted)
            self.assertNotIn("这是助手补充", extracted)

    def test_excludes_published_content_and_readmes(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            excluded_dir = root / "公众号文章"
            excluded_dir.mkdir()
            (excluded_dir / "旧文.md").write_text(
                "## 逐字稿\n不应提取。\n",
                encoding="utf-8",
            )
            (root / "README.md").write_text(
                "## 逐字稿\n也不应提取。\n",
                encoding="utf-8",
            )

            self.assertEqual(self.module.extract(root), [])


class VisualSystemTests(unittest.TestCase):
    def test_theme_reference_preserves_capsules_and_dedup_rules(self):
        themes_text = THEMES_PATH.read_text(encoding="utf-8")

        for phrase in (
            "极简高级基底",
            "风格胶囊",
            "背景语法",
            "组件密度",
            "图像气质",
            "轻量反重复检查",
            "Gallery White",
            "Mist Report",
            "Warm Paper",
            "Mono Margin",
            "Quiet Tech",
            "Dark Editorial",
        ):
            self.assertIn(phrase, themes_text)
