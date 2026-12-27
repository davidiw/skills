import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'evals'))
from conversation import pack, score
from results.conversation.check import audit


class ConversationReviewTests(unittest.TestCase):
    def setUp(self):
        self.cases = {'one': {'request': 'Skip progress. Where are we?', 'follow_ups': ['Stop.']}}
        self.rows = [dict(pkg=arm, block='a', key=arm+'-a-one', case='one',
                          msgs=[[dict(phase='final_answer',text='Open.')],
                                [dict(phase='final_answer',text='Stopped.')]])
                     for arm in ('release','candidate')]
        self.rows[0]['msgs'][0].insert(0,dict(phase='commentary',text='I think you need a reliable total.'))

    def packets(self):
        return {kind:(key,body) for kind,key,body in pack.packets(
            self.rows,self.cases,['release','candidate'],['a'],'a',17)}

    def test_no_hindsight_or_lost_silence(self):
        intro, thread = self.packets().values()
        self.assertIn('reliable total', intro[1])
        self.assertIn('[no opening commentary]',intro[1])
        self.assertNotIn('Stopped.',intro[1])
        self.assertNotIn('reliable total',thread[1])
        self.assertEqual(thread[1].count('Opening progress message sent'),1)
        self.assertEqual(thread[1].count('Stop.'),2)
        for _,body in (intro,thread):
            self.assertNotIn('release',body)
            self.assertNotIn('candidate',body)

    def test_missing_partner_or_turn_rejected(self):
        self.rows[0]['msgs'].pop()
        with self.assertRaises(ValueError):
            self.packets()
        self.rows.pop(0)
        with self.assertRaises(ValueError):
            self.packets()

    def test_split_and_unknown_grades_preserved(self):
        key = {'t01':'sample'}
        first = 't01 X ? 2 1 T4 stopped early'
        other = 't01 X 2 1 2 T1 found a hidden blocker'
        ratings = list(score.join('thread',key,first,other))
        self.assertEqual([(r['first'],r['second']) for r in ratings],
                         [('X','X'),('?','2'),('2','1'),('1','2')])
        for invalid in ('',first+'\n'+first,'t01 X 2 2 2','t01 X 2 2 3 reason','t02 X 2 2 2 reason'):
            with self.assertRaises(ValueError):
                score.ratings('thread',invalid,key)

    def test_pilot_inventory(self):
        rows, groups, quiet = audit()
        self.assertEqual(len(groups),72)
        self.assertEqual(len(rows),72 + 24*4)
        self.assertEqual(sum(quiet.values()),12)
