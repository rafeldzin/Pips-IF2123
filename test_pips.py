import unittest,json
from pathlib import Path
from solver import check,valid,solve,reduce_rows

class Tests(unittest.TestCase):
    def test_archive(self):
        ids=set()
        for file in Path('study').glob('*.json'):
            p,=json.loads(file.read_text())
            check(p)
            self.assertEqual(p['id'],file.stem)
            self.assertEqual(set(p),{'id','date','difficulty','access','url','archive_id','cells','regions','dominoes'})
            ids.add((p['date'],p['difficulty']))
        self.assertEqual(ids,{(f'2026-12-{n}',level) for n in range(11,21) for level in ('easy','medium','hard')})

    def test_boards(self):
        for file in Path('data').glob('*.json'):
            for p in json.loads(file.read_text()):
                check(p)
                for gj in [True,False]:
                    path,m=solve(p,gj)
                    self.assertTrue(valid(p,path))
                    self.assertFalse(valid(p,path[:-1]))
                    if gj:
                        self.assertEqual(m['rank']+m['free_variables'],len(p['cells']))
    def test_region_sum(self):
        for clue,ok in [('>4',True),('<4',False),('5',True),('=',False),('!=',True),('>5',False),('<5',False)]:
            p=dict(cells=[[0,0],[0,1]],dominoes=[[2,3]],regions=[[clue,[0,1]]])
            for gj in (False,True):
                self.assertEqual(valid(p,solve(p,gj)[0]),ok)
    def test_duplicate_tiles_and_holes(self):
        p=dict(cells=[[0,0],[0,1],[2,0],[2,1]],dominoes=[[3,1],[1,3]],regions=[['=',[0,2]]])
        for g in [True,False]: self.assertTrue(valid(p,solve(p,g)[0]))
        p['regions'].append(['2',[2]])
        with self.assertRaises(ValueError): check(p)
    def test_screenshot(self):
        p=json.loads(Path('data/screenshots.json').read_text())[1]
        ref=[(0,6,1,6),(1,2,6,5),(3,8,3,4),(4,5,0,4),(7,12,5,5),
             (9,15,2,2),(10,11,1,3),(13,14,4,1),(16,17,5,0),(18,23,4,4),
             (19,24,2,6),(20,21,5,2),(22,26,0,2),(25,31,3,3),(27,28,2,4),(29,30,6,4)]
        self.assertTrue(valid(p,ref))
    def test_global(self):
        p=dict(cells=[[0,i] for i in range(6)],dominoes=[[2,3],[4,4],[1,6]],
               regions=[['5',[0,1]],['=',[2,3]],['7',[4,5]]])
        path,m=solve(p,True)
        self.assertTrue(valid(p,path))
        self.assertEqual(m['additional_fixed'],2)
    def test_inconsistent(self):
        with self.assertRaises(ValueError): reduce_rows([({0:1},1),({0:1},2)],1)
    def test_fractional(self):
        self.assertEqual(reduce_rows([({0:2},1)],1),[({0:2},1)])
if __name__=='__main__': unittest.main()
