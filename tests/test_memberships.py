import importlib.util
from pathlib import Path
import unittest
import subprocess
import sys
import tempfile

spec = importlib.util.spec_from_file_location('memberships', Path(__file__).parents[1]/'scripts/summarise_memberships.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class MembershipTests(unittest.TestCase):
    def row(self, gene, pair, calls):
        return dict(gene=gene, pair=pair, **dict(zip(['M','T','S'], calls)))

    def run_rows(self, rows):
        return module.summarise(rows, 'gene', 'pair', ['M','T','S'])

    def test_prompt_overlapping_methods_need_disjoint_stack(self):
        result = self.run_rows([self.row('a','p',['TRUE']*3), self.row('b','p',['TRUE','FALSE','FALSE'])])
        group = result['groups'][0]
        self.assertEqual(group['union'], 2)
        self.assertEqual(group['overlapping_method_sum'], 4)
        self.assertEqual(group['exact_patterns'], {'100':1, '111':1})
        self.assertFalse(result['stacking']['method_counts_are_disjoint'])

    def test_prompt_unique_genes_not_sum_across_pairs(self):
        result = self.run_rows([self.row('a','p',['TRUE']*3), self.row('a','q',['TRUE']*3),
                                self.row('b','p',['FALSE']*3)])
        self.assertEqual(result['global_unique_by_method'], {'M':1,'T':1,'S':1})
        self.assertEqual(result['groups'][0]['support_counts']['0'], 1)

    def test_missing_and_duplicate_calls_fail(self):
        for rows in ([self.row('a','p',['TRUE','NA','FALSE'])],
                     [self.row('a','p',['TRUE']*3)]*2):
            with self.assertRaises(ValueError):
                self.run_rows(rows)

    def test_padded_identifiers_fail(self):
        with self.assertRaises(ValueError):
            self.run_rows([self.row(' a ','p',['TRUE']*3)])

    def test_duplicate_headers_cli_fails_before_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'source.csv'; output=Path(tmp)/'result.json'
            source.write_text('gene,pair,M,M,T,S\na,p,FALSE,TRUE,FALSE,FALSE\n')
            run=subprocess.run([sys.executable,str(spec.origin),'--input',str(source),
              '--unit','gene','--group','pair','--methods','M','T','S','--output',str(output)],
              text=True,capture_output=True)
            self.assertEqual(run.returncode,2)
            self.assertIn('unique',run.stderr)
            self.assertFalse(output.exists())
