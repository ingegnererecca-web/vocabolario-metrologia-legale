

def test_paragrafi_facoltativi_non_sono_definizioni():
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "strumenti"))
    from estrai import sembra_un_requisito
    assert sembra_un_requisito("An instrument may be equipped with interfaces permitting the coupling of the instrument.")
    assert sembra_un_requisito("If a respective OIML Certificate exists, and if the requirements in 3.10.2.1 are met, the tests may be waived.")
    assert sembra_un_requisito("The requirements in 4.1.2 may be applied separately to each cause of fault.")
    assert not sembra_un_requisito("instrument that measures mass or weight and may be used in trade")
    assert not sembra_un_requisito("weighing instrument with an indicating device, used for direct sales to the public")
    assert not sembra_un_requisito("difference between two results obtained for the same load when the method of balancing is changed")


def test_sezione_terminologia_finisce_al_capitolo_dopo():
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "strumenti"))
    from estrai import terminologia_oiml
    testo = ("T Terminology\nT.1.1 load receptor\npart of the instrument intended to receive the load\n"
             "T.1.2 indicating device\npart of the instrument that displays the result\n"
             "1 Scope\n1.1 Application of requirements\nThe requirements of this Recommendation apply to all devices.\n"
             "4.14.4.5 Additional information\nAn instrument may print additional information if this is clearly correlated.\n")
    termini = [v["termine"] for v in terminologia_oiml(testo, {"id": "x"})]
    assert termini == ["load receptor", "indicating device"]
