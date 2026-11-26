import unittest
import grade_reference as g
import screenshot_inverse_studies as s


class StudyTests(unittest.TestCase):
    def test_correct_stored_aces_convention(self):
        self.assertAlmostEqual(s.tone(.18), .2668981341, places=8)
        # Equivalent to uploaded coefficients with denominator 0.14.
        x = .18
        a,b,c,d = (v * .14 for v in (s.A,s.B,s.C,s.D))
        self.assertAlmostEqual(s.tone(x), x*(a*x+b)/(x*(c*x+d)+.14), places=12)

    def test_curve_floor_and_white_point_are_not_invertible(self):
        self.assertEqual(s.tone(0), s.tone(-0.001))
        self.assertEqual(s.tone(s.WHITE), s.tone(s.WHITE+1))
        with self.assertRaises(ValueError):
            s.invert_display(s.display(s.WHITE))
        with self.assertRaises(ValueError):
            s.invert_display(s.display(0))
        self.assertAlmostEqual(s.invert_display(s.display(.18)), .18, places=10)

    def test_quantization_results(self):
        rows = s.quantify()
        self.assertEqual(len(rows), 262)
        # A quantized code is still an interval, regardless of chosen inverse.
        self.assertEqual(s.q8(s.display(0)), s.q8(s.display(.00001)))
        self.assertGreater(max(err for _,err in rows if err is not None), .1)
        self.assertEqual(s.q8(s.display(8)), 1)
        self.assertEqual(s.q8(s.display(60)), 1)

    def test_unknown_exposure(self):
        src1,src2,t1,t2,f1,f2 = s.exposure_example()
        self.assertLess(max(abs(a-b) for a,b in zip(src1,src2)), 1e-6)
        self.assertGreater(max(abs(a-b) for a,b in zip(t1,t2))*255, 1)
        self.assertGreater(max(abs(a-b) for a,b in zip(f1,f2))*255, 10)

    def test_zero_saturation_collision(self):
        code = g.parse_code(g.NEUTRAL_CODE)
        # All bands have sat=0; Simple has sat=1, so effective key.w=0.
        for i in (13,17,21):
            code[i] = 0
        u = g.uniforms_from_code(code)
        p = (.7154, 0., 0.)
        q = (0., .2125, 0.)
        self.assertNotEqual(p,q)
        out1, out2 = g.grade_linear(p,u), g.grade_linear(q,u)
        self.assertLess(max(abs(a-b) for a,b in zip(out1,out2)), 1e-6)
        self.assertTrue(all(x > 0 for x in out1))


if __name__ == '__main__':
    unittest.main()
