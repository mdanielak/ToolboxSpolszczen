"""Prevent the packaging workflow from outsourcing plugin/delta coding to the user."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ('providers/antigravity/workflow.md', 'providers/codex/workflow.md', 'providers/claude/workflow.md')


def read(relative):
    return (ROOT / relative).read_text(encoding='utf-8')


def flat(text):
    return ' '.join(text.split())


class WorkflowInstructionsTests(unittest.TestCase):
    def test_unity_coding_workflow_is_mandatory_and_connected(self):
        package = read('.agents/skills/package/SKILL.md')
        bepinex = read('.agents/skills/package/references/bepinex-portable.md')
        developer = read('.agents/skills/package/references/bepinex-plugin-development.md')
        self.assertIn('bepinex-plugin-development.md', package)
        self.assertIn('bepinex-plugin-development.md', bepinex)
        for workflow in WORKFLOWS:
            with self.subTest(workflow=workflow):
                self.assertIn('sam napisz, skompiluj i przetestuj plugin', flat(read(workflow)))
        self.assertIn('projektem `.csproj`', developer)
        self.assertIn('Skompiluj kod sam', developer)
        self.assertIn('Dopiero po kompilacji', developer)

    def test_copy_installer_is_default_and_delta_exceptional(self):
        package = read('.agents/skills/package/SKILL.md')
        deltas = read('.agents/skills/package/references/deltas.md')
        contract = read('.agents/skills/package/references/installer-contract.md')
        self.assertIn('instalator kopiujący jako domyślna metoda', package)
        self.assertIn('Delta tylko wyjątkowo', package)
        self.assertIn('napisz generator patchy', flat(deltas))
        self.assertIn('[T/n]', contract)
        self.assertIn('maks. 3', contract)
        for workflow in WORKFLOWS:
            with self.subTest(workflow=workflow):
                content = flat(read(workflow))
                self.assertIn('instalator kopiujący', content)
                self.assertNotIn('game-header-pl', content)
                self.assertNotIn('→ `deprecated-spolszcz-header-jpg`', content)
                self.assertNotIn('→ deprecated-spolszcz-header-jpg', content)

    def test_readme_templates_have_no_jargon(self):
        for name in ('CZYTAJ_MNIE.txt',):
            text = read(f'.agents/skills/package/templates/{name}')
            with self.subTest(template=name):
                for jargon in ('zastany', 'snapshot', 'operacji', 'ratunkow', 'przt'):
                    self.assertNotIn(jargon, text)
                self.assertIn('ODINSTALOWANIE', text)

    def test_large_game_mode_is_documented(self):
        translate = flat(read('.agents/skills/translate/SKILL.md'))
        self.assertIn('tryb: duża gra', translate)
        self.assertIn('review_tools.py rozmiar', translate)
        self.assertIn('**tryb kroczący**', translate)
        self.assertIn('**bez pytania użytkownika**', translate)
        self.assertIn('archiwizuj_review.py', translate)
        review = flat(read('.agents/skills/spolszcz-review/SKILL.md'))
        self.assertIn('**Tryb kroczący**', review)
        self.assertIn('**bez zgody użytkownika**', review)
        self.assertIn('## Do decyzji — porcja N', review)
        for workflow in WORKFLOWS:
            with self.subTest(workflow=workflow):
                content = flat(read(workflow))
                self.assertIn('tryb: duża gra', content)
                self.assertNotIn('100 000', content)  # próg żyje tylko w `rozmiar`
                self.assertIn('review_tools.py rozmiar', content)
                self.assertIn('archiwizuj_review.py', content)
                self.assertIn('bez pytania użytkownika', content)
                self.assertIn('nałożeniem po jego zgodzie' if 'codex' in workflow
                              else 'nałożeniem dopiero po jego zgodzie', content)
        # Tryb zwykły nadal zakazuje agenta na rozdział (Codex) i trzyma jedną sesję tłumacza.
        self.assertIn('Nie twórz osobnego agenta dla każdego rozdziału', flat(read('providers/codex/workflow.md')))


class EvaluationSkillTests(unittest.TestCase):
    def test_final_evaluation_skill_is_wired_into_every_workflow(self):
        skill = (ROOT / '.agents/skills/ocen-spolszczenie-smart/SKILL.md').read_text(encoding='utf-8')
        for marker in ('docs/REVIEW-RRRR-MM-DD.md', 'Jakość tłumaczenia', 'Wierność', 'Klimat',
                       'Technikalia', '1–10'):
            self.assertIn(marker, skill)
        self.assertTrue((ROOT / '.agents/skills/ocen-spolszczenie-smart/templates/REVIEW-ocena.md').is_file())
        for workflow in WORKFLOWS:
            self.assertEqual(process_stages(read(workflow))[-1], ('ocen-spolszczenie-smart', 'reviewer'), workflow)


ROLES = {'translator', 'fonts', 'reviewer', 'helper', 'expert'}


def process_stages(text):
    """Łańcuch etapów /spolszcz z workflow providera jako lista (etap, rola lub None).

    Workflow są pisane osobno pod każdy model (inne narzędzia, inne sformułowania),
    ale kolejność etapów, bramek i ról ma być ta sama.
    """
    flat = ' '.join(text.replace('`', '').replace('**', '').split())
    chain = flat[flat.index('game-recon →'):]
    chain = chain[:re.search(r'ocen-spolszczenie-smart(\s*\([^()]*\))?', chain).end()]  # ostatni etap + jego nawias
    stages = []
    for step in chain.split('→'):
        roles = [word for group in re.findall(r'\(([^()]*)\)', step)
                 for word in re.split(r'[\s,;]+', group) if word in ROLES]
        name = re.sub(r'\s*\([^()]*\)', '', step).strip()
        stages.append((name, roles[0] if roles else None))
    return stages


class ProcessStructureTests(unittest.TestCase):
    def test_every_provider_workflow_has_the_same_stages_gates_and_roles(self):
        reference = process_stages(read(WORKFLOWS[0]))
        self.assertIn(('bramka 1', None), reference)
        self.assertIn(('translate — kalibracja 5–10% gry', 'translator'), reference)
        self.assertIn(('fontpl-v2', 'fonts'), reference)
        for workflow in WORKFLOWS[1:]:
            with self.subTest(workflow=workflow):
                self.assertEqual(process_stages(read(workflow)), reference)


if __name__ == '__main__':
    unittest.main()
