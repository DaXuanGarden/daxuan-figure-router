import copy
import csv
import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC=importlib.util.spec_from_file_location('display_coverage',Path(__file__).parents[1]/'scripts/display_coverage.py')
MOD=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(MOD)


class DisplayCoverageTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.rows=[{'id':'a','database':'expression','q':'0.01'},
                   {'id':'b','database':'immune','q':'0.9'}]
        self.write('source.tsv',self.rows);self.write('actual.tsv',self.rows)
        self.manifest={'schema_version':1,'source':'source.tsv','id_columns':['id'],
                       'value_columns':['q'],'scope_column':'database',
                       'required_scopes':['expression','immune'],
                       'views':[{'id':'A','actual_tables':['actual.tsv']}]}

    def write(self,name,rows):
        with (self.root/name).open('w') as h:
            w=csv.DictWriter(h,fieldnames=['id','database','q'],delimiter='\t')
            w.writeheader();w.writerows(rows)

    def test_complete_pass(self):
        self.assertEqual(MOD.audit(self.manifest,self.root)['views'][0]['actual_records'],2)

    def test_missing_record_rejected(self):
        self.write('actual.tsv',self.rows[:1])
        with self.assertRaisesRegex(ValueError,'coverage differs'):MOD.audit(self.manifest,self.root)

    def test_changed_FDR_rejected(self):
        rows=copy.deepcopy(self.rows);rows[0]['q']='0.0001';self.write('actual.tsv',rows)
        with self.assertRaisesRegex(ValueError,'changed q'):MOD.audit(self.manifest,self.root)

    def test_duplicate_across_pages_rejected(self):
        self.manifest['views'][0]['actual_tables']=['actual.tsv','actual.tsv']
        with self.assertRaisesRegex(ValueError,'duplicate record across'):MOD.audit(self.manifest,self.root)

    def test_subset_requires_reason(self):
        self.write('cohort.tsv',self.rows[:1]);self.manifest['views'][0]['cohort']='cohort.tsv'
        with self.assertRaisesRegex(ValueError,'selection_reason'):MOD.audit(self.manifest,self.root)

    def test_zero_scope_must_be_explained(self):
        self.write('cohort.tsv',self.rows[:1]);self.write('actual.tsv',self.rows[:1])
        self.manifest['views'][0].update(cohort='cohort.tsv',selection_reason='Accepted positive results only')
        with self.assertRaisesRegex(ValueError,'explain absent scope'):MOD.audit(self.manifest,self.root)
        self.manifest['views'][0]['empty_scope_notes']={'immune':'Tested; no accepted significant annotation'}
        self.assertEqual(MOD.audit(self.manifest,self.root)['views'][0]['scope_coverage']['immune'],0)

    def test_unknown_record_rejected(self):
        rows=copy.deepcopy(self.rows);rows[0]['id']='unknown';self.write('actual.tsv',rows)
        with self.assertRaisesRegex(ValueError,'coverage differs'):MOD.audit(self.manifest,self.root)

    def test_duplicate_source_rejected(self):
        self.write('source.tsv',self.rows+[self.rows[0]])
        with self.assertRaisesRegex(ValueError,'Duplicate record'):MOD.audit(self.manifest,self.root)


if __name__=='__main__':unittest.main()
