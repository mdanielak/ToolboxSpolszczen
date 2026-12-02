"""Dekoder pól MonoBehaviour bez typetree (szablon extract-text) na ręcznie zbudowanych bajtach."""
import importlib.util
from pathlib import Path
import struct
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / '.agents/skills/extract-text/templates/unity_mono_no_typetree.py'


def load_template():
    spec = importlib.util.spec_from_file_location('unity_mono_no_typetree', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # bez UnityPy: importuje go dopiero main()
    return module


def unity_string(text):
    data = text.encode('utf-8')
    return struct.pack('<i', len(data)) + data + b'\0' * (-len(data) % 4)


class UnityMonoTemplateTests(unittest.TestCase):
    def setUp(self):
        self.mono = load_template()

    def test_small_field_is_aligned_before_next_string(self):
        # public bool show; public string title;
        buf = b'\x01\0\0\0' + unity_string('Tytuł')
        value, pos, _ = self.mono.read_unity_val(buf, 0, ('prim1', 0x02), None)
        self.assertEqual((value, pos), (1, 4))
        text, _, _ = self.mono.read_unity_val(buf, pos, ('string',), None)
        self.assertEqual(text, 'Tytuł')

    def test_bool_array_is_packed_then_aligned(self):
        buf = struct.pack('<i', 3) + b'\x01\x00\x01\0' + unity_string('dalej')
        items, pos, _ = self.mono.read_unity_val(buf, 0, ('array', ('prim1', 0x02)), None)
        self.assertEqual((items, pos), ([1, 0, 1], 8))
        self.assertEqual(self.mono.read_unity_val(buf, pos, ('string',), None)[0], 'dalej')

    def test_typetree_strings_skip_monobehaviour_header(self):
        tree = {'m_Name': 'DialogueBox', 'm_Script': {'m_PathID': 7}, 'm_Enabled': 1,
                'title': 'Witaj', 'lines': [{'text': 'Raz'}, {'text': ' '}], 'count': 3}
        self.assertEqual(self.mono.typetree_strings(tree), [('title', 'Witaj'), ('lines[0].text', 'Raz')])

    def test_unityengine_value_types_are_not_object_references(self):
        cli = SimpleNamespace(typerefs={1: ('UnityEngine', 'KeyCode'), 2: ('UnityEngine', 'Sprite'),
                                        3: ('UnityEngine', 'SomeStruct')})

        def sig(kind, index):
            return bytes([kind, (index << 2) | 1])  # token TypeRef, skompresowany (1 bajt)

        parse = self.mono.parse_type_sig
        self.assertEqual(parse(sig(0x11, 1), 0, cli)[0], ('prim4', 0x08))
        self.assertEqual(parse(sig(0x12, 2), 0, cli)[0], ('pptr',))
        self.assertEqual(parse(sig(0x12, 3), 0, cli)[0], ('pptr',))
        # Struktura o nieznanym rozmiarze: błąd zamiast czytania 12 bajtów jako referencji.
        self.assertEqual(parse(sig(0x11, 3), 0, cli)[0][0], 'unknown_tr')


if __name__ == '__main__':
    unittest.main()
