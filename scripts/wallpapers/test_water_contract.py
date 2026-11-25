import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from check_water_contract import visible_alpha, inspect_metadata, inspect_pixels, verify_rgba

class Gate(unittest.TestCase):
    def inventory(self, state):
        return {'water': {'state': state, 'evidence': 'unit-test fixture only'}}
    def test_exhaustive_alpha_pairs(self):
        f,o=np.meshgrid(np.arange(256,dtype=np.uint8),np.arange(256,dtype=np.uint8))
        v=visible_alpha(f,o)
        expected=np.floor(f.astype(float)*(255-o.astype(float))/255+0.5).astype(np.uint8)
        self.assertTrue(np.array_equal(v,expected))
        self.assertTrue(np.all(v<=f))
        self.assertTrue(np.all(v[255,:]==0))
        self.assertTrue(np.array_equal(v[0,:],f[0,:]))
    def test_missing_water(self):
        self.assertEqual(len(inspect_metadata(self.inventory('present'),{'files':[]})),3)
    def test_visible_mask_not_footprint(self):
        findings=inspect_metadata(self.inventory('present'),{'files':[{'path':'water.png'},{'path':'water_mask.png'}]})
        self.assertEqual(findings,['COMPLETE_FOOTPRINT_NOT_ESTABLISHED','LOCAL_WATER_OCCLUSION_NOT_ESTABLISHED'])
    def test_unverified_not_absent(self):
        self.assertEqual(inspect_metadata(self.inventory('unverified'),{}),['SELECTED_FRAME_WATER_UNVERIFIED'])
    def test_absence_and_contradiction(self):
        self.assertEqual(inspect_metadata(self.inventory('absent'),{}),[])
        self.assertEqual(inspect_metadata(self.inventory('absent'),{'files':[{'file':'water.png'}]}),['WATER_ART_CONTRADICTS_INVENTORY'])
    def test_metadata_pass_is_not_visual_acceptance(self):
        self.assertEqual(inspect_metadata(self.inventory('present'),{'files':[{'path':'water.png'},{'path':'water_mask.png'}],'water_mask_semantics':'complete_footprint','water_occlusion_evidence':'test only'}),[])
    def test_pixel_gate_rejects_erased_underwater(self):
        a=np.full((2,3,4),255,dtype=np.uint8); f=a.copy();o=a.copy();o[...,3]=[[0,128,255],[0,255,0]]
        v=a.copy();v[...,3]=visible_alpha(f[...,3],o[...,3]);w=a.copy()
        q=inspect_pixels(w,f,o,v);self.assertEqual(q['hidden_water_pixels'],2);self.assertEqual(q['water_alpha_mismatches'],0)
        w[...,3]=v[...,3];q=inspect_pixels(w,f,o,v);self.assertEqual(q['water_alpha_mismatches'],3)
        v[0,2,3]=1;q=inspect_pixels(w,f,o,v);self.assertEqual(q['opaque_occluder_leaks'],1)
    def test_registration_and_white_masks(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'m.png';Image.new('RGBA',(3,2),(255,255,255,128)).save(p)
            h=hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(verify_rgba(p,h,(3,2),True).shape,(2,3,4))
            with self.assertRaises(ValueError):verify_rgba(p,h,(2,3),True)
            with self.assertRaises(ValueError):verify_rgba(p,'0'*64,(3,2),True)
            Image.new('RGBA',(3,2),(0,0,0,128)).save(p)
            with self.assertRaises(ValueError):verify_rgba(p,hashlib.sha256(p.read_bytes()).hexdigest(),(3,2),True)

if __name__=='__main__':unittest.main(verbosity=2)
