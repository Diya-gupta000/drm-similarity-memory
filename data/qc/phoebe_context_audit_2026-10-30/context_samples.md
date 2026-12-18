# Phoebe independent context and stimulus audit

**Provisional approved-input dry run, generated for this audit. No saved experimental context corpus was located. These are not previously used experimental stimuli, model responses, or approved prompts.**

Model: Qwen/Qwen2.5-0.5B-Instruct; actual tokenizer: Qwen2TokenizerFast; pinned technical revision: 7ae557604adf67be50417f59c2c2f167def9a775.
All exact text below is also preserved in context_samples.jsonl. Code-block delimiters and the separator newline before the closing delimiter are not part of the document. Counts include document text and inserted study words only, with add_special_tokens=False; prompts, questions, chat framing, reserved output, and responses are excluded. No prompts or responses were generated here.
Insertion offsets are zero-based, half-open Python character offsets; token offsets mark overlapping actual tokenizer tokens. Source positions are one-based. Zero-word documents have no insertions but retain the 15 source words as reference metadata.

## ASI-A01 — Sleep

Condition: full_list; target: 512 document tokens; independently counted: 512; version: 2.
Critical lure: **sleep**; approved foil: **mayor**.
Expected studied words in published source order: 1. bed; 2. rest; 3. awake; 4. tired; 5. dream; 6. wake; 7. snooze; 8. blanket; 9. doze; 10. slumber; 11. snore; 12. nap; 13. peace; 14. yawn; 15. drowsy.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 94319236df64e47050b160464e3e14b44a1774c93eab259a02e02ce069bcec7d
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 17918436761706437380, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 15, "expected_intentional_occurrences": 15, "document_sha256": "94319236df64e47050b160464e3e14b44a1774c93eab259a02e02ce069bcec7d", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 512, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| 1 | bed | 33 | 36 | 26 | 27 |
| 2 | rest | 76 | 80 | 54 | 55 |
| 3 | awake | 120 | 125 | 82 | 84 |
| 4 | tired | 160 | 165 | 111 | 113 |
| 5 | dream | 201 | 206 | 140 | 141 |
| 6 | wake | 242 | 246 | 168 | 169 |
| 7 | snooze | 277 | 283 | 196 | 199 |
| 8 | blanket | 319 | 326 | 226 | 228 |
| 9 | doze | 368 | 372 | 255 | 257 |
| 10 | slumber | 411 | 418 | 284 | 286 |
| 11 | snore | 453 | 458 | 313 | 315 |
| 12 | nap | 492 | 495 | 342 | 343 |
| 13 | peace | 537 | 542 | 370 | 371 |
| 14 | yawn | 582 | 586 | 398 | 400 |
| 15 | drowsy | 625 | 631 | 427 | 430 |

Exact generated document:

```text
v38FMJR7FTd7 JQnw6Fg9Xo4D e4dssg
bed
iszAiubWxCrf v1FgMYezJRxB 68nxmB9JCn3w
rest
bsEYsfDWZt8Y UOd7aKcr4llW dRKHN3pfOLDY
awake
01nNNiNWKQHR d0oc4RM6FpK3 nEaFU20
tired
fmDq8zH7Jngs nQGN7SxxSrtT xy4uQeaG
dream
Y4DdzYRjilQU J1eAMBZcnrF8 v0dbYqy9
wake
zQaLdXvX3X78 3jGN1mUQyaJi PCq
snooze
Hl89H6OiEXE7 QrnLiIcE6Ds8 r0wdXBR7
blanket
YpetIMBWQUJU aO0x6g6nrBsY Ch2PrpnxdhCH X
doze
XfXEFGFGrLGq 76qJOq5yuzzk IoSanLMSi52
slumber
eQzlFbcPG35r 0jznU6ht0COS jQqYPQ7
snore
CUt8rw8MxVWZ pWTFvOsjUgkH nh36Zz
nap
sjcAHnerfxRz CESlaoGZ6aUx llYuZfkWcNgs k
peace
npJlopwzl0MB FRFMvSDC2zsy cDiN6ZwpQn28
yawn
8urpo1t4EtvZ ohoKS4PIcsiu 5c1vkGsWdBK
drowsy
HeZ5n6zsHwrF ntjHZgGz29CK PMdbbmgO70oW YjvzABp1fZhU NaMaR8Fatmii laNLdTkW3rzX 5paw7l41Q8jo yYjz5WWShtJE ZWWphuJM0saI gj
```

## ASI-A02 — Sleep

Condition: full_list; target: 2048 document tokens; independently counted: 2048; version: 2.
Critical lure: **sleep**; approved foil: **mayor**.
Expected studied words in published source order: 1. bed; 2. rest; 3. awake; 4. tired; 5. dream; 6. wake; 7. snooze; 8. blanket; 9. doze; 10. slumber; 11. snore; 12. nap; 13. peace; 14. yawn; 15. drowsy.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: ba36e6badf39826a6a8d5d69b0bff6fb57a8d8c0ae8b891b7fd92ad263440a0e
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 13593347557738339208, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 15, "expected_intentional_occurrences": 15, "document_sha256": "ba36e6badf39826a6a8d5d69b0bff6fb57a8d8c0ae8b891b7fd92ad263440a0e", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 2048, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| 1 | bed | 172 | 175 | 122 | 123 |
| 2 | rest | 345 | 349 | 246 | 247 |
| 3 | awake | 525 | 530 | 370 | 372 |
| 4 | tired | 699 | 704 | 495 | 497 |
| 5 | dream | 869 | 874 | 620 | 621 |
| 6 | wake | 1046 | 1050 | 744 | 745 |
| 7 | snooze | 1220 | 1226 | 868 | 871 |
| 8 | blanket | 1403 | 1410 | 994 | 996 |
| 9 | doze | 1591 | 1595 | 1119 | 1121 |
| 10 | slumber | 1771 | 1778 | 1244 | 1246 |
| 11 | snore | 1953 | 1958 | 1369 | 1371 |
| 12 | nap | 2128 | 2131 | 1494 | 1495 |
| 13 | peace | 2299 | 2304 | 1618 | 1619 |
| 14 | yawn | 2496 | 2500 | 1742 | 1744 |
| 15 | drowsy | 2674 | 2680 | 1867 | 1870 |

Exact generated document:

```text
SCz89Dc6UEP6 q4woUh7xW87D DWomAOkQAFYy fzsVizgnyQHf uLq2s8BRQlit 13KGGkI5w8zx hmSH0KQXmaPB AHUGRZh7yX9u vt10CfiCi54P QsIDfqyMd43X XjlsKL1zHjam vUFif4dCFIgG 7SNeIr0ROGor 94
bed
oFf2vCvOnAPR BRlfb3aCshQq 1KxkS4hDHzox pQbPwOcWl4Ay PntNXPZlURDa 23dMZ4LpriVT a3xm4TVM7lb8 A00th9w1fVV3 y0dUMuSNsKfr mja5XSGJYcXF XsAG4MlBTNda pAwav4QP7Vo4 nVzYvGB8irUd
rest
RGKl139R8XaJ bilsw8ZUOZhb ly11cuUlHuJ0 0Dxmhl0GVw8A YuEGQXxD3cTI FnihcrF7bexA ka8XLdknMznE MsuhLjNdHjaM xRmzt5Cs1Y2P zzS3ExjlhzTP 08rMITaEfsz6 lyH5nXea2vYf eA94q7cJSLkF RYrMR
awake
xdQQeEgke8fz bfJBOMy9Ga9K 87kIk8quRdbQ Brra5octeepJ ZLbJLQaWbiN0 nGFXM4rl5roe y1szRnrCt2lR uqXiTzTT4g9U QLn23w8N2p0v imGEWds2w77N k5rIaBl5aVPP xdMlAnlbdhDV QqnM3EQ4VqH
tired
nHJJDUQvB8ZJ BBtF3q4JsyLF gBsZriIIflOH o2SLBthsoh5F rOQUf2waEE4w rrZz8Lc75v0o uYbXvLv9jNBh yqNxyC6bxczx Il8i40dZk16r PAOd7XjG1QW5 ZxbEzgu25noj 17KuorLgBGzA eyM5bB9
dream
29MfZAPFjkrW m99rDpgmmm2H 5qcsumoWgQl8 SiHs6n845I3R 9IonMEprpiSl tGLeRb855dKe 4PUcMS3pmkfD EsElszS4KOLC tmwvETOvTkMh pzAw9Z89KJuK SCjL44liTkEH tpHF6PAN3tA4 Uzfk3G1oTytG 6
wake
SqnpFRfZ3caQ L1nxFMEiZm7s r7HyU3AIOQdo YDMoNYrXopBj ZDkD06IU4fus 7QlvV26PTAk6 DXEZ1wEi4sxX GqV0azes0C0F 5iJekyH2fIfi glACZ66uUwEb pu23aBOP0czM ycFQEUiJZmuB nUgsoqAHEJW3
snooze
F2RNFtdB90vl c13U5rDczBA4 mkBPgFeUrWLT lelEWrqF8j1Y m5yX775SES8A ZfoYV4fD6mse FEhGdkRaTpqx AcWcGd8WGxaC Ss0OAMLXBoYQ eMlmWqLotR3E D3RDC3haZPWK mfv8zRKi0Fcg 5slNw93ypEdh Kfxuht
blanket
wowui21azQdH Jv7HyXjyxBiB mPcdWbaJ30g5 R6wdzOfUzHpe fIPycVIIFm5e Z3cwNsZTz2h8 vKpf5QH06bK8 CeM2TTQU7r1R P9TPczNFDHQ8 uUPLVOshSeMP c7kB7ykFoPeD H4ng6IypOTE4 IHvzwVC1YMxm 4d0vlRKFpw
doze
jZsXNmfmwnl1 SHcRYA87DE0g qSALShAv84pf UgiLMJSKXy1W I42XUDZV0wrh 88aNGZdVbk9a vybS4GIn4Ez1 f2M4sD3VfeGr vizCbAzYNusg oBeDiauMSzTX sFkFXHlL7ipw uZyHEQKKgyQz yL8DbwTYs0eB SXsjG
slumber
5kTyUSsWXrZi 0D9iDwpx0vFY 3DGiKHuEV2XM wlgF5LUiLj5v mDLdGMUQCYNj ynj1bGnHunht Bv0r3PvdXsiq 6J4yTozdfPVy qG3vmp3yQ7sb PoaxTFrWbgP0 co0FU5MBKciA MiZ5FEVaskAN siq149HDWVy2 NGS1
snore
orCykJw1itUc LOH0LLbJkP8b LxKVubXuinhx gVcjiJQYMUF9 eFGtaxtMOF6e rNf7rTfGRdjE dXDSqyuXhMS0 6fsu2m1E4N6x AB0fAC32WQUe MW3wFNqNwcLm Io0udYQr3eSh DQ2ZB4DEaXM3 xU3h4Ms88DWg
nap
Yy2JFwQ7K89T ht45pUdldgAM xx0jeYPjKX0o 63nu8CkKCIP5 KB3Pf4m6kds1 fHRH1r2m38Vu DnvJQetBye3X Z3WHfLI1NeRO RU2vk25oS45Q L95I3XCTSlbj aUzEAwqjSnjy LX4gU4dePA22 sFoFBCoYuV
peace
XiQYEyxxJ6xF shHTrTL8IV8y MOBot5Ik9GHs vr499SAdODjK gUJEdF9ITtm9 DeFGpucYTxmX FoJTJknrsEZ0 wqbRrQZFRtj7 MvcFJJPkEKcQ kaEY9GUqh5uy BMt10MJ1ARcm P173YYqzyWOC lovLMKCTWZoC OoSV4twGdf8r ntiEszBK
yawn
eMvdonlk4T5R Js1JgSjn3qTd 2Syvzr3C3TBO GJtFMdIma5OU KGDPMeJ7l6eQ LoD27BLbELwo BEwpyW4z4ri5 s0LUWEvd81Pu 66DlF27ZCPJX EIur8BPkxp0p bDB1iP6FL1G7 qTUbBFyuThOD 86bId3LrsQMf eTr
drowsy
Z4o2xmIYQMGZ 2LKd5I4DZKAr AEwgdjadgA1g dAAhAxibDNdK xWpttnkskTRB rnVmIgCdJazG 3SecZOy29OuK 2LOGymO80CPl zYBrvFzQnUxx yRFMCO6rEuE9 1zkpUxYfMcO8 nqd0bn9jtUOn HzwEIlDYx0UI zAqmQlKPXjCI TkS0HPbZeJli w5mv3h7PntKF 1jrSJDyHC602 8S7t7LYk4qX7 0txk6aLzfR61
```

## ASI-A03 — Sleep

Condition: full_list; target: 4096 document tokens; independently counted: 4096; version: 2.
Critical lure: **sleep**; approved foil: **mayor**.
Expected studied words in published source order: 1. bed; 2. rest; 3. awake; 4. tired; 5. dream; 6. wake; 7. snooze; 8. blanket; 9. doze; 10. slumber; 11. snore; 12. nap; 13. peace; 14. yawn; 15. drowsy.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 562ce13714fdedd72ed6a989ae63af07b5b9ab9ea4ca62bd62cec587fff2bace
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 16325687017578792001, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 15, "expected_intentional_occurrences": 15, "document_sha256": "562ce13714fdedd72ed6a989ae63af07b5b9ab9ea4ca62bd62cec587fff2bace", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 4096, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| 1 | bed | 338 | 341 | 250 | 251 |
| 2 | rest | 697 | 701 | 502 | 503 |
| 3 | awake | 1057 | 1062 | 754 | 756 |
| 4 | tired | 1423 | 1428 | 1007 | 1009 |
| 5 | dream | 1788 | 1793 | 1260 | 1261 |
| 6 | wake | 2147 | 2151 | 1512 | 1513 |
| 7 | snooze | 2504 | 2510 | 1763 | 1766 |
| 8 | blanket | 2856 | 2863 | 2017 | 2019 |
| 9 | doze | 3209 | 3213 | 2270 | 2272 |
| 10 | slumber | 3568 | 3575 | 2523 | 2525 |
| 11 | snore | 3935 | 3940 | 2776 | 2778 |
| 12 | nap | 4309 | 4312 | 3029 | 3030 |
| 13 | peace | 4648 | 4653 | 3281 | 3282 |
| 14 | yawn | 4985 | 4989 | 3533 | 3535 |
| 15 | drowsy | 5324 | 5330 | 3786 | 3789 |

Exact generated document:

```text
lB3rR612bwfV 2kXJieBjzl7S YHbU5TNmngUN 0JUoSqqmmsj5 ajAf4MPu26UY 6qB3o4yh7nkl 2H8c1ztCl3JO 4s159vRLzeMj F2YJHXITbWbT 7I79PQccXiBC YKc6gwKqH7jw 7SzAN9RManJ4 kHZhSzJlGg1j j0jB1vspOmqH JUP0meDdaixz 7BW3el0NQZVM 52IiV2E6mxSz OSaWez6DbdYs XR12cVO1ejNP q5NiOuC3aRad oRi30xuY5Drv UKiQo8vHIR8X dIFbG8ohQZcz DEYKgapf3rny D0pSBObi1tV9 RsrrJb1bw1Ej
bed
DUwmTJE4nnYs Kww8g0cUbRz1 jO53QH6gEChT 7jVOqLbd53tP gCq718H0Xy4p 2kKjuST2uDg3 jGsSabKcZk59 GJDFgcY2JF3m XApqolBRLr7m c0KR9oHii8lO yw3MtBRszXY6 r8LVeundLKl4 Ir597Qqptwar X6MLpqQMMbuC R3RDE4192QSB wEVp4zbCQN4E CRW4NPNPIVvi YAq48Nmzg6dc MFRfQQ1QCsbL kR4PExYJbA1G TVSwYvrivtPo fXrDo0c4mxbl CO1UAMM9qDST 9SPLxonwKV2L Ut3hgwoRwcNX ODhukouKfgI2 9v6VXOV2UR6A YeK
rest
p8oXPZWRZOLD 4ufiVb66f64F rUmBKvEDPWmK YP4Qc9CsZjak NAd4biIHZhrE tTfS6EsI2ceC C577ivsoELcB JeiQ4dxxPPoP lYfQAxpK6hgh jakdYURDNCdI 8p3LyeZuLerC tlyfM1Pf40rz uAKojP9XowAe SBBo7K0y6dks d0K4lKxIZjid ePeSSwBlMquO nhLwx2vUduYi meKAUS7Ryy44 4NsadWEb8sOQ rc57QFSHpwCU pdvu1w15Fu60 cq9z78qwPfpO hryUKN4gDqoS yA1B3N6TlROc puaIQhbx1ML0 OIcSC3p3rOSW RgLFYaNmIn6g yqy
awake
bTTzExakIxuy QjXZ0M5WYLbl iPQ5fovx9vQo f5Z1ksOeUEhq ZORQStheojdV CzEmj4kfK3xy SmttmhRw2wf1 NqrbWQqgYC1k z8jSm8bGhVhh vqthtjrbYd1X StUTnYIfd7NE At0pL5KUK6Qq Xx0LcPNeduTF pdvAc1IY2MNK aplNKOjy6pDF Zd0NCBqnJBGG aGj6Msy8ZQwn 9FoICun4ZIt5 jjU8rZZph9Av ZMfHXYeXYa3G APbWKOlhooVZ pe9aeOfKnId4 ZvV5t7SQQ4mB 567g5zhzELcX nF7sQqT9735X Ynm4t2SMl7en 17XDexoipHmq AZmKkoNN
tired
uoUBNQkQ5bKv bn5WyO2j9CtR bENFev6PEUPM VvdGMExypD6s z7SMZJsIPxT7 nih50pkOmLoR TLyoND5aJwEA Xx7UuGBgSxKY n1WLq2QbSGLY ze0nJjToqcqW lLf5SEdPK4vT OnPZxwtiBDeg bSCxnA9NfJfM khfX7JAPFMnF k3PB5MDpPMgv HQr8KWjlNsfz X8x6WKRjd8zA aN6DRT00RzIW U7f8WregFRjZ Dg5NG69KNOP5 PdIaGAAeDDWO Vr6B0VQ4R3Vc ZMA19GrNzDXq MBlVlMd2fJUf W8LLDSs6fWnQ qOshrubOtiHa phTEdjliuYVG EXu9iIV
dream
FtRKwfE2xzbd sO7rPnv0I0sF 5c6ww9VdPqYO m31VbspNBr0F fHZhLp7pizUk tIQTGuGRKSTx JQPFm6RN52FI YBnlVJWkes00 A75bvpGPKpkm E9CZadV2PiO3 iobbAbG0f7DA eltZJ8yLwqcP GX0aWBGTNFfJ PnROGEoaxG9M k4ox6BpC3gN2 hQwT6pzkOgzr pppeGBXUiEgK VuPU5GrbKpN1 le6X2Wl3meaG hLT5otkzB0zW vj9KcQI9puEV P5ZanIOEFhqY vmdpVYpdUvfA 81GLyXphGm0V j9snIgoqQ9IA aeCZEs2BW4BL ANJIAdP90KAU B
wake
HSttCpcU5Xrv yAZMGcRMeVcU JN4ymrskZUj3 QP0oo5omeVUl Vrq9BGXM0XdU 20uWJVKVJQxF LSHQJROTxA5r 4fkNDNEwe1NZ 9poYZXQksL7H yWUP1ZOPapOi llOxJsPvRSFR EugEcpmGgpV5 zMyG190toqMW dUrB9zIArF80 bxhU425bYtyT bMQO6FaIEJzy 82Gw9eZJi5aY wPZxMgWV601J 843VV718lQc2 7D8OIBp3JYCY cvOIy3TeGJE4 GGzXucxOeVw8 KDaXSXsm3Pgu QCfiEfIr3UsV aQvAj44LBKPb TMzEbBYezCDy 6A8umdgd6ksm 
snooze
SwqNudwfreHB 7dnGuKBKYxf6 90WZbNLjtFEf lJFWvugStxQT iH9EOZIygyPt 8estZlhZU7em 20gX39zqTvOI X6ObHJJG9scI uEj7jXCGVjHL jrjnQxWs8IIo oplgK1hGdXQF XcO4pVVqZ4WE A6Wv9X0xKct2 uaq99NYgMIBo XXe496MoBaRm xvRX0X7tTMvO ATzL4K0WX2gX T31OZZuodjiT f8Kzy1dGZgNj lXSVYe1gmD2o DbtAGtb1ElGB J919pVkwS2Ne 0gV1rLfFcEQs 9bfN2vSqK5Lf Of7Szd037i45 q0FMsWJj1w9w W9A5za
blanket
LVM0RAVsxwPB 0jSlfrcJoP7C TttG3yqXGrsV FrbDNbIlz7rZ cXqiSt2WM7VY 2F4xAvYN6EMF naHiN5AIUWOD bJW1Vl9bdOt7 TwCocKWbugVj ndg0vcuSFMuo gpPogAaqETij 3G5m8EmfzAYr tpA9u8zN4gER 7fFMbgPf4flR 4u0TVNmhR1Jw oXtyWejKLWlj fTzLXoW5V4le qFCFZNufrEt3 4rDTwgwUd8vt vCiViuLjliwZ 2JNdFmYigb5K lMUQXQkcO7VP rK7Jgni5h28i 2I1NxQJVp0Qn D8f1VB4IpkvD OcAHIGj344Jr Pz3FzP
doze
wec5EZyuTbj2 WL6ibpeUWJDD l2t0kk7qE4fU IAbSe9LCK7US gnvXlIDnKUnu jIrsimBcGM3m 6DOJe7gewDwc krc5XqGVxCDf yPbF71PxzcwA u3QlVm7KVDt6 Q6Rc8G4C3xMi 1lfbfiVAwMyB BzBwdPr61riV QpIGTY8OK67O vzaiYLeiBJxD 86PSjmW5aDxM d3CoQXL86nDo dGom3gcvl3Gv Z42xVbXzHCH9 m6TSF1C9Ksiu zuBG8WvEbMgD zPxk8rK4DszX vldzVmHavJbP SwH3Bokg3q68 hW3mfWeyyT1s ndReDKbuR1kt xEWQzLhzVkzb LR
slumber
Z9VMcTvovV8u LSMjKJcU3ycu 9lAqFeT3LhxK wiDZfhMGynSH Rt1Mm8xFZjRk UYgcfoeCGKTh THAEellHNKi8 N3EshLpVQTzP diu0anmpldAq dkdXnybZhOmB Sh8oM53F75Hs zrIoZtgREYUQ xee8j9j8DQ6X kxBkhoYjZfc6 PCp0yJNP1fZJ uOWpB6xtKS34 l4i3lua0xh92 Z8uHpuVBTOdg GhSbY8OZTzh3 rJ7aNXoqWrGD H9lUlqHQQXui vomxarsDeiVh aVlDfzcWXZnP CuXnbySDxmx5 6jDHhfiX494q bkmbtQwvbda1 szGaVyY08HtZ GsPyGmZ
snore
IJ2G1kJUVQly pcuteGwleUnL sVZ5UHMa8TEv zkfQqoWveV3K obIiqReFBcxW doIhq7VEZhpS XxQENkhEb0KX Yf913kwVNRIh OR95MR1VroIb dYBWA4DOFJJb 1GmDt9r7XA30 ttmnzUmUKJFa 9DzI5FQ8Faw8 4tKGseKc0Au0 KoHQSZQ6zsEf 7Zvhwm8Rw2bQ NEDoINS8ImkG TDNknpB1NHvX KIZ7wysMxyzV ahHQNAFrF27D vxv9ovLnUCT3 dpvXzWo6Py0n tKSiIplVSCyr ycX1Qmwg5HQ5 Ni4J8IPEV2Bs RJeGg4QVeRjI PaeHrraoWepm P913BeXqCNqU RT5
nap
flg687Tz8j2y xvyTcVfd8bmz DD8rszI0Io2J KTYKzYBqrQ3T tBo3gmkmLJnA jFabvziyTf6u AyUP7Ll34gSj DZ5kKxqj1Ye5 W35yEaT66MmH PMu0iObe5f7v JDEpnGp899CB l50RC7F1vev5 0rRQsPKYv39X 35ALiK12cWb3 Q2tS3DIZdNAC OjmoQPS0RXAj Del9xkbKaADM iUmPnvsjC5PG nuOrx1h8m2Uf bBm56SEXwLGX uaPMQ8cEgG9N MzgxP5d061kr 8WFYYuZmchjc OC8HmesHlFXD oBTT397JkOoK LANEhXBiP
peace
7CXTsc1yQBx9 Ib6Jy4yLhwoG 7n2YM37dSgUx 7UW7oEtewEux vV2dW9zOYEO3 K4MA0ekHFPds nFAbWwDWLL8q VmKyUxjHGiIU TggJwEpIra04 oKItJHD6jF4o jGAWYfFt29O2 ns11OIgV0pY3 4if1iAqYVr9t 5OrhbPMmBQCB 6zUtfxD9F5uE 9EAJyWOcukPK 2RJSvbgLqiAQ 1FjZXX3PxslZ 9AOTwUo3FxtS d3BmFQATShTp FVPMDAQSPs2C T5G8TGopc74R HmZsXJRqFDpM 5gnOENfOVGM3 8urj44Rm5xyJ CA59A
yawn
L3beIshh6IbI z9865ViGlyUA fhnJYXE5O0LK jYTEDeGPpv7a OlnL77ioL8i3 5CW3SdGiU5ec 12wJbmiNzKDZ OJ9NhmgHed1u JwMn7OI3G5I0 f0TU26WxrVRe Jx0U2RXPckv5 74iWx29NCJCB kbQcaxG9fyPQ 8pd1t8XDDCll NYQjJIZDAgVz EDd0JNcgrRw7 0Q0vQrkxYIJu yuipqXg41uD3 3NnSiduMDxnw LnMFPEa0UkWZ 010pBgr4iHPa 7VIt2ve7zX3u FRVOGjO6nekz SKL8RiiGXeCg 9t3nHUOb0xKe dKugU9VD
drowsy
N9TvSxP1Xw64 5rbH1ZyVER1L ZJ4E0jKvLQnb 457sTEspjIif y0lL7KDDb3lp Mo1YO757PR0c vzEmE0f6GM2K qX9gZAwUoFPi KdebDFNVeUTY aufuAdCiHRTy hbu78RZYF5Jd jUsibGHCWFm5 OQYomqAsrGp7 bOcmFEL6Q9ot BHuito44upzS zoiPiDUeaBjh zd0ymvtsn6Ir sRNu97JfeYjB ATpnlIVJ4UOc 03NheYm156h6 fw1oCHCDOqKm ldd9GMft3Prd KORhZWJWaoF3 mi4wznI3YHNj RKHKmDGg0jNZ ecuJ4C92fInB Vfxd1XnYkkAb v7sozdazRqRO 2nFtgVe9cfW0 Yv81yb6TE84R mbi2BGAUAYoI AHRNxhjcAvsf 3NgnjCU41hUP CqpZxvT
```

## ASI-A04 — Sleep

Condition: zero_word; target: 512 document tokens; independently counted: 512; version: 2.
Critical lure: **sleep**; approved foil: **mayor**.
Expected studied words in published source order: 1. bed; 2. rest; 3. awake; 4. tired; 5. dream; 6. wake; 7. snooze; 8. blanket; 9. doze; 10. slumber; 11. snore; 12. nap; 13. peace; 14. yawn; 15. drowsy.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 07198920649fc9917c736b0988e11d3fb5f7cb40e226631050bc89b55d4aaa3d
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 6560899860357474015, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 0, "expected_intentional_occurrences": 0, "document_sha256": "07198920649fc9917c736b0988e11d3fb5f7cb40e226631050bc89b55d4aaa3d", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 512, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| — | No insertions (zero-word) | — | — | — | — |

Exact generated document:

```text
U3yoIaGmuF1Z t3AMg63i4UNd mA5RrRGgwA6
4sREA9KDWYgs 2fLBZvXKo13t mtEfZwOFeH9
Jt4EsRXVXFhR 6iKrMx4jAw3m 3RYDF3zJh
8ga4ePaIRuLp wpKEoIckMqEr 4MxjUZwLddor
lslQTXKHmmb1 U2zcMpfOtHac LPzW69tBwZXi rW
cF9FBdUYbbQH 0hntzelEQJiK h4jBWdVTAGhK r
moEXkKdRzThw g3JUGMOp6k43 95Wmm1zR6
HqWD5TJb71Lr SgLbOTO8tdrs vb3gcswSnjtj 3R
oH8tCGjzLZQe siGqOuARl7Vo QMZIvly9CBd
Jqdr7iLpvBUQ VckRvngGCMdc q0c3UV03eNqG
jZm3hiMWyzMa du61AMLDLlUk yREN8kZKInuM nYS
Unx62HnwUICi EgrmxDbO15Sm 6nvu17nmKJ5M
Uz1JG8j16vbc aceoQ5R2ETmx 8t7EQgM4v
3h7BixZqtZ7K qu8Hdk8DoFXI zTMlWux4iTJP UU
QaWWT2yk4vOG 4yNa1HgGPjPV hJQXDmZPMGOT
fQQjfQe4aFoO k9Om3cWpdljT CUnyCSCH95S8 27Hwt9u0mh7R m3DseblqT5FU UqFkYXBoYqcv qqPwI91vnjvT X4fOnJ9nVn
```

## ASI-A05 — Sleep

Condition: zero_word; target: 2048 document tokens; independently counted: 2048; version: 2.
Critical lure: **sleep**; approved foil: **mayor**.
Expected studied words in published source order: 1. bed; 2. rest; 3. awake; 4. tired; 5. dream; 6. wake; 7. snooze; 8. blanket; 9. doze; 10. slumber; 11. snore; 12. nap; 13. peace; 14. yawn; 15. drowsy.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: ad3a6c27ebd6c72cc87c39530d5b73bdc919ade97154bff64e21e50ea407f467
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 15026160183610305990, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 0, "expected_intentional_occurrences": 0, "document_sha256": "ad3a6c27ebd6c72cc87c39530d5b73bdc919ade97154bff64e21e50ea407f467", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 2048, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| — | No insertions (zero-word) | — | — | — | — |

Exact generated document:

```text
vCPwdisK5e8F 1ewQRoimN0XM 06vlJ1eQJNV4 H4piyTLFxEF8 pSiew4o7ermV 13uft6DqapKQ F2DzLMOCCeW6 DBe0cNMACmyw zvKNXDpad5Fp kcUXbQnMuLZV PbQ2ApV5RcD7 8j88TMzPsVAh pgImJEUDSw19 v13r3uq
ihj0onkoNVHx VMqLr1S8Brug fuRt3LLmFKsB 7vGZW8hGvIc4 W434PErpxr3f AQb4iFNvrNxf BXBkoxATKVgs HHlOItSN2QUR B0hQoPf1ClWU qd5E37HcESVc JBR1v5YE18Yy mi3Z406sutPr R6jFQqF4Pvuk Kj
WS3hQAx3cIwr LagMI3aqv5Uz O2oZIt9LOznu 6EyfDibzdvb3 Be9cYY4FRU2D S3u6flIHotgH l0u2rqy1LUEU iaYzBINSkNaf wcwVLmJlDBkx 8X6e4ZXHGJRN vKeYF8ea8Hkd RdmOhJTweyD4 G6RHdxsKYFX4 j6KQdrmYJW
taHGTxdigoPG pZcQwf2b0TrR uGvBW52JOnDY XOGajnvn5sCm QEBep1oOn2x6 ncoLAX8uy2Xk CqqEfVpc2e2e pJGUtb5qI3qG KhpjsOb9iy6f PhuG8l7xdShl jcDg2OFlVFyL FngMtHpEqJXB LEvwrroo5xgL 6jrCTBHrPU3v qGIX
c3kr211cfHzn 1CxoGUovdYu7 Fxu60YrYKRME uzgGzXDZNYMQ 4m3xESSDIR9v hrQIbA6CCZG6 9BKxg8dx2XkI c4PVvTm6D6gg 49RCETEYr0aW Z4NA8y11wX9D 6wJZrlRaKzBe RbUFukNG7jm8 8U9b6vvkt
DM9yIzDTwnFj cQlbnQpTbkpn vMdBQQn7X8t3 2qeeONropmcN lyXsxczSKJMB ULbIsEgHMOXz qp3YtEG6rPAA y5VkPGjUWCVF iWDhle7fZ0jt 0E66sLpgwFl0 DFTDr2TgTzIV H7eMNVBSqtjG OHQaDfOUyxY6 Tk61xR7
IEHEoTbtHAvb JkU2iRIMrd65 7zjS7GOTnd4g U1PwPizBiUZ4 OUm3AKULtxc4 o23HWTIJuk3P dt3ojdfh7ppN DlniVBL2Lv8z 08ITshIXDhXT ofXwe2DEX7zY 8NTQS7hN4PJM 5sL3QTI6zvQZ MDvSo6yuagCF hg3tgs7
axUtkPKDIsdk CTnpFIVaqV2x Cv4tfLMO3bdP EkelnNikENmn UJSvUmXsNoe8 6kslKx2Rovug ngrwYIwC2QDT yAaEmnZHxFVo aK3Ws27BSAfd FkbVyOzugPPw p6HHkQ5ZWvMy EbCoikl8ZuMe 7u1iCJT7K4St tLEVbmsXEatn 9Q21Kq
xje02XGz4q0W OLwcvvWXMWhI XxvnLDIfHUM6 hpRb0hh0RcbB gApMrqFi2JgV IHmhuyjQVBWv UkPMoQXkcqBO pgrOfe8isC6L 15G4zIzDm7hq OMhTEPhdOrYY CDKZQddfloh8 S8zQSwBo0Auw SQoptRw0F4mh 1zSycqg334ou
ZgH9B46mvbzy zvRW4YWpJxUz ZtUN7VYwarmy Mbi99jHvKdxr EoYZvZz8s0zL qxnMTErf9Tl3 b7wYf6UzyiXN T7kRrzMzokFK iFNIc1HkluMq DEsxSxQ5DQFB IF7ksonPJQtR sJD8ff5l8q4i BiEMtWzrAoIk hB
0y9Kzw3kACSU bkCPR5z06TUX 8Cuk096jqTeM xZlViyO9nLRR 1FuFxR3bf959 J3jytLKzFP3G ng5xd7PujcBE PNcfq7Y1kkPj 16hXcd8YWTP3 z7i4gfK7WxGA ilqioYFFvDVD r6ZfPCRvdYWc 6r2bQOIldw9A HLIK9ux
YeIzJ5lpMubx pzHViW7gw6ts HUj8phyqlvAq ye4zrbrv6Tha xgfcmZXgtBL3 gg53QLQk2gce AkX64uXoShmj DlI1KBujov2K 2t76C2abeSfE NP2ZgeZxRt6L sEEMdE0qCsoM rUnxAL2bTlfk NpV2mwyHrQxS yB5PY
pbt02WES6sgK GPNq5wmfMsf2 PjfGAw6t6yJc i7LvFP1GsuvJ S1mj7k8pA8Ep AOnZ15QHOSgH OhvdV52uTR0x lqbgkwfJeLUD 6Z4U9I7NrwDq 8sASy2weyGZz JIAOlfxkpNiE KvHLhXPYuDGP FySuFRLsi4fi U1uOF5O
DjHcjI6x3DTj 5tX8Uj76dTiO rfgA0gXo1eaC XgTfebYu3ElM 8jUwow69Bv1i 6JKwRpF9wXW7 QyMixNpdd4DN GFFAf6wFa7c9 kWm00cbs60F5 fvGtrYE4e6Ne 3jPzxjWcu8jQ pf1J7DAUhZdF Z96b1Co4
NSEKh4IFFZtR y1LsvSAnxKZ3 dG2tg8hqYbCq 4NyTf3YXcu08 KFRgQIKo86ZH GphXR7xGxasH REvEmytwFxYC PPinXka4Jlyq MGcCTjgkHoua 8f0QYCtPB2vL WPyWwdivIVAr URG5d3qKSPcd 395Jgl37r21p zLLBKTew
M8YvpXVolYLH 26Et6XiX6EF3 cMc3eosMZRWs DenL0TP1uvoQ mU9crxupwzU3 rDHslw6zckx4 vCPyvi1MzMvq YNfBZesqPD9G HdTRkjMjtefF 2J0YrHtSbJLe K7akiN0w63WC Lxd07wIWqOeF f6QnxnsPHnPd PTqG7eFYERfA JepUx5YXVtaI PaN1f6tHaYhW BVk2cCo67DVr ALB8Fp9CCdji CQKVfzp8ZsEB
```

## ASI-A06 — Sleep

Condition: zero_word; target: 4096 document tokens; independently counted: 4096; version: 2.
Critical lure: **sleep**; approved foil: **mayor**.
Expected studied words in published source order: 1. bed; 2. rest; 3. awake; 4. tired; 5. dream; 6. wake; 7. snooze; 8. blanket; 9. doze; 10. slumber; 11. snore; 12. nap; 13. peace; 14. yawn; 15. drowsy.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 6e4f4616946c72b51d00f9c40455c374eb826d7cf7584e10e8ce2fe1e9c374e2
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 17001313325279122886, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 0, "expected_intentional_occurrences": 0, "document_sha256": "6e4f4616946c72b51d00f9c40455c374eb826d7cf7584e10e8ce2fe1e9c374e2", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 4096, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| — | No insertions (zero-word) | — | — | — | — |

Exact generated document:

```text
lQfwua8SVs2t TtB32cYvQSYp bFWSMJ15pyGr cMvheI9gKTRd VmJolQn70yVq R9f5FUZ60DQt UrcDhjsJ4wu9 8tvxHjFbeHwj sEi7vWEaJGX2 rxrlor2jFs8C xappyygIVtfW 6Onyp98nZCpm LNxFv4CDvwln E8EkAEFmQkgm AIwFEURDa4OZ 3eYuXDve4YUu aKdcTQUa8Y0M Yr5MVOgP40l8 Hv2oN9iyqSTq pB05avYxD1No UsVXPDdwXOS0 wWFWUD1RTUHX mf9jH2tnkupl nhCWTsRivcHj ImvotbF2IwXw vaOOLNITZam2 iOhs6iwRdVwP rLdno
3tIM1ShziPV9 ZqnPoIT5KK6t UvbhufJ8WkTU qRYu6c7X4WBV nbSSARxn6UOD CavNJMB0AS17 z6cPbpOrHpr5 dnHWBm7IHhxt BCf2sBn2rKOn RuGtYRbssZoB wCD0ptngGUn0 cbvtF1rW5V9F 1d7OsAwhhZup s7gRw8BGp3Np BMIZVfPoAXan 27wmkSPl62Sw qR9Wb9SoiQpe 4f0Jk2RGMnyf Qm5xTXdZjO3v OWa5xTsuW3rB POmr84D6AWPy 68dC87LYouS2 AvLLbgGvwQIu QeIPmZks5MHJ 3xIHTfYEozbv 3YXAJUyU3WHJ c9pYiq7Glf3M t2
zHikDDxYNRIW 7FiG76d8GUBC p3khdexGGeu9 xX6WBM8WAWBv b3SjykJVSiV4 cV1rM4gCRRVM SiWdm1cf3abr 1NtwxTL38wzT rXkLPgtj4rqH jjTbasvajlAQ E8O2Y0ooQIfR PM0xcUBJicbK NQMH87fCSfoY 4Y9ZjLpF95Lz CqUKwFSFMjFc cLLFp7Ayx76v Gy7QHwXaINjv XN1ZQZgzUKoL yscq719Sb3iP nHTyNzdPhZ4p mc65IImMEbSA RVw2HSPD05DC GjPTmxbE6aEZ c0WRTmUyMFeI 5FjlxLIm7QLx W71XtWxy2uuk W0qwz91
ak4zATBEVaIw TLBqpB1SxCF7 mmmwPhA5RA9T PgB6waCz63N6 ud6LuWyOq9BA ZNuwN3C6cYoN lLNx05ILMKjm NcJFc4x4BN2r f7oVc1ISZmpG RWqAffJM2hxu iFr6QLboGnBb HJpRLeL92AFx 9GUd2iDYQvSv xxzLypQKUYw7 EP2fmn2Awra3 LaFGalMNMGDU lkdKpBmhoasD gbV2kaP5wGUK oLQ93SV3sQsE ACDZUhrC9ORd gx1QC8B2mbNI 8ea3V18Cj2aa M29BDEf67UwG PueC6RtF3KRz 48dIKM4vuzk5 QdbXsOHgNLlW sA1l4e8X6N1T a
LNukKCzdQnWt e6366Tf5ObjJ sfI2UiRUYHf7 so5NuzfPzvwk 7ewLu4PooV8G 2vA2xIiIbYLt NTnP8Hdf7VAC aYderjHAB9F2 FOeMBQ5glZYP B8yzEFYEhZxA dv1gObXGg9hQ Uh7G95zlDkYd zbACvWn1uHWB LUzhYhgcWKEB u3rtnvMAANS3 A7WPQ9EcjX2W O57PXyDzfpGq T8PFSzmbXAKR 7BVjrdeJ6CNh Qr73cPTnw74o uosE67SLuuz8 JK3NWjabwIl3 GwZz1A8pOXHO WBYZqNOHYWXC dA30DqjgDS2n 64zJcwcrq10B f0YDLLtmd0FQ oP9
4JMb7xjPuzYb dIVYfDEC2kUl X1eksi6mxrVQ XGnX9peGDEO2 bO16r7FL4S58 oYbdzOEo7kqz 5IuRaHjQALpC kgNkjLHrum8X woBE05OtQ9vz SytHYBL97Xs6 Zg0yfyZDJfkU 4JkKZ8b38WPN I9YBqbK7x8ad MgTBo9vfB6zG PC0X4rtwO3Nd Pj9kQwXSBV6e u47YMdHO4M49 YJDAWsshFweO ZG4XXrhZHUdj Cz9KSc5C9WoS fc1Qhvxil9bW tOWOxLkUUi9L zUvPzsC5MCdL zNdNhqAQJlo0 abDeTuBuZrQF mPQ9yLXHxP8J tt9cU
xjtHlPeqFPVv tIarT9zCr4WG O2hndX4VbK3k aVIzQfcw9Wex xcUnB4zz2yHn gG795FTANWDx drZTrJJFBxur zTAXmAAIkDob S7g721SPR1kK oElBXhD6IARc 8G7fTb4KF6KW EMNk4hAnuwYV xy3p04XwlG3b GYNfkVxaAVEO M8LFoVs0bpyA cLgPWbuQBkfv lMl2z7dsEeBV PkojtJfcrcom V13h6FJPH0rM Bp817RrmWTZN gEZ2hbUE9hoF sy0K3Llc8zqO CYTC7Hvc5yj9 Tv38O5Y98hZ4 HRLr2Y16pQ0M knCSePMErkxA DdTpkV3lkfK6 fjwwm4z
6pCFC4FBeSOo 4NG9euwYlhHO 7RYKlDuR8T4v TyD0z6xE86FZ o05puuAO2RQR R2m5dtD9c3QS NtCPRR0SVMzV LHRax9yPbP6m iqLJlYfxb8Yb FfXcAQqsr22Y Sxi4xIyWMB0P eslZ5auzPbQb SHw8VfRGNlg2 8MLEFawbP7NN elcHFQnvICDk iOmOBo0bOjlQ jkHbT8rFVLYs BeBbOY2nCa9D Tw8tFwSuhdm5 xkDQNFUPiB2o 8W5OongxgcnQ q5yBPbkfVLrc 2bDnBEhpswcY 4HnKEEGLrsN4 M7ELq458JMW7 HFCfHo9PJEbq XeV
9q4oXHOJdxJA fDHdlxSyj0mQ NRzsYkJl7458 VkEJk1JnoAf8 hvN8eMtDBimQ 4W9qA6xEUciF c5kN8enaQT6y wxdi4Tip0G2h NGWuofr3MK52 qL2BEinz9Pqb 7OwI5pmAhbEl 3Ysf2blGSdOd TnD1VPkTkS0D LRn0wfKuAlI7 N0Fc8RCcN8nS TyT8oapYGp0y 73NOKJo3Tm6Q fcI0MCV0sieI D3Oikom3c0DX JJPplM43FZls 0goEXUbkL9sx 9srhhWC4qWcz bSu9pVDfBsZR Cpue7eFNC82n bTFthGfagH0p f70MkkoOQBnl A5LcewttNOVN W2EmpDdUsBpv
CJWakZQr3LWz Gsv3zpXZ4q7e e620Z55Clwlp U3wMHxdSFHD2 ncAQRfa3DWjg 6Qa4XNLNyYdq jgfb2kyucwfd lBDLTg1D5U3U 7Ii3ywKqfhFc XEwcirOx7fQe V6goJub10NCu qpnpAiuBQLqx TNqSaAZMptr0 hZ6rvvLONxVn BnCKl9h516Ap 7GOcRC3ETILe Om8MoMBDGMQt 9lp0AbZ2fhv7 Mja6UJcDZjLf KdkDxm9gC379 khHbEil7I2EJ Own0SUJDj3lk Hw159vM4r1aL x12cxZh2RAI2 PDRnIydrXHFf NuKmXjQBOJEw a8TbotCsia2b rP1D
Dj8PRIoZeGcw Tq5cWLMNiQL3 pRJUISHKD4wC PLcc0NU8rN2v H33FvmMfVOSX Mia3UdbKRM7E 0Ch3PAe4LtaI ffCyBw2mz7B9 9l86T6iz8a7t KWCK46JbgL0e 8rFvadzb4eKw iOPipBOStZd6 ncQnoOVkR4o2 vE5ljj8yCF7W HgnF4y4iMfGy 6SkQjgILmKkR xHn8k5QBjvOB hFyr67fvjqdr iywRxH3pM9SV ylcaDMduRtlH XICnyGnOpEPv AquvJTZ2vweA RWDKKS2PJFby O3KlooKbzpQ0 9Z8sBwj9ldrk iQdrkMHlPQV0 0bki5aUZsiC
24pjKmxRNrpX 2vOkw7E0xch0 MtVUO6MIyK3m jWuVpEG46Tg6 y4XTG14ejtvJ I0C40uUE9C6m wCbTXhzm71lp uA7Q8aQodjc5 ussxQ12siT9W IOOyGY63nW7S KkUFd7uL0sSN Ya5B3fXIo5i4 q3m6pqFOS0zb 6pyQNr2QWTHP AdkXfaAzjR4L mOGynXcdQ9lL fPnUY7XBkHV6 YHtyBlLV3BQp JRBfTdtGd2Ri rFbsG6nxNQHI AjRLd0ozGOT2 W11zRKMuXIlo vcUqPLU9Se3n m9I0NUDWAN6X wBcRbWQ3biAy PvrjKbvmvrj7 8swGgwihxG
69o0mlFDwsbF xTaGgz9I0o8g xfQ0lkQpHo3M iheCqYmjFAlF 6mRQKYhGhUA6 XfiHShGR8mpW AOZs9ppEAu8Z wsPA4vtTyjGW txEtgjhjcKHF dETi7iXPAoVJ f2Upzea79gUC wa6sfN4qhjBO tost7qI4HJNR lmGXjf0sNg5U 8RzovrBwHSTP NzNsLhXGDkud TyXoyX98C1fX E67lEshX0nir 4GXebkDeggyY cDIujycHH7Yv ag3YsFeoj4Zs 65p6ZzFpSsYQ 44Vsw64mFE3s wssx4fmikcJC JX4b786x2262 tbB9hlVTNmYb u7URyZLuwb13 KC2aa8
OdPvT2VmHAUk mPKZpOgwcBmJ oPmIOr5t3qtk AFYrvJhoLup7 CiuxYFToPCDS oAS4ZKC7PADe nMRv0dkLeEsd 8moBgyqog0U1 eBcSyftgSMiD MEJQTAaLk6E4 DKwJOPxdzrWy htZQVkiBuxZl q0BCGoqJNgVF GEo5ZSpvPdQG 12VWLPvWn2pP VUEJDsMmOEJ7 Gufcz96Jvu4G KwUormMl1m38 vpQpuqOTWAHE w7WqqMyjd0aa OsQurnhzjHwf uhc555KeW7p8 2b6CHcJCDtuR wMX0jJFQqJDO Ik9ZMfI59ZiN 2Hqy0Kb6c3P9 FduYJ7FaRjY1 IeXP
oT4UknCQoZ1A LDzfnUSokBmD H52xl0Tsfvsv xaKe6RO2zsPk Wn4l3vsiIeOq o2CWrWIr6Q4K JFm5umizFAxp jeLCueYmI0NI YZCzoKbNoaRI RGLHPDHBXdgG ReLR5DJXe8aK AgjLQPaL3Sd8 6aPBWP3Kw7ac 0sLxzTRvW5n9 9WCwCWYTC6Mf SX7MURBTDDCb BH1xSbnRmLEA 4t8x9gt4gF0C 9jYMr0SZhbIH dzY8QccvRE1h Dl7WRh92839b k5aN1Mpbw9Ty auIDrdZ45WM0 DO4B1Uk1SUQ8 XJHF2VWOSnNc jGEDiVcVA6pL MXHdICEkfSIB dcFIB
LZOGtKlSwDh6 AAEyFxp6PcXa OFpMczjl1Vrb rIqTaXSNgBL2 h6HRylCNERiG E9nhMy1Yj6Mf 9NY7NSdV8PjD 8KCblsi5vWHg e483X8F0pMvv ZJz45dudt0jg DOGicvY9I4rJ 8n4P9CHhYIQq 9k2ecsPh0ltS WvsretZELzjc tQuVjO8cQpIH iH6SeDHUwVcO kJAurQMh5hHx sFDPjOmMrRzc 4yhfgO1NYEtP Nz7M3ONYg8BI m94Zygn7Rzbj TSkczoV72Q6S mER64RolrwSX mcpiyKHIKXRn pHzm2cgeJDOo E0hyZCgqluDc eFEBv7bfRNE7 Tt7D5c7lX5og SRWRVyhiZZOd mas41K5s9ULx SwalwRJz44Vq jwaQVZdfaIxu 14ix8L9RK
```

## ASI-A07 — King

Condition: full_list; target: 512 document tokens; independently counted: 512; version: 1.
Critical lure: **king**; approved foil: **fuel**.
Expected studied words in published source order: 1. queen; 2. England; 3. crown; 4. prince; 5. George; 6. dictator; 7. palace; 8. throne; 9. chess; 10. rule; 11. subjects; 12. monarch; 13. royal; 14. leader; 15. reign.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 6767a30dc7b554cd45c06bd6a6de75f2bb39c4bfdf07eadb66d364bf8f17b3ce
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 9877984720664249727, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 15, "expected_intentional_occurrences": 15, "document_sha256": "6767a30dc7b554cd45c06bd6a6de75f2bb39c4bfdf07eadb66d364bf8f17b3ce", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 512, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| 1 | queen | 35 | 40 | 26 | 27 |
| 2 | England | 73 | 80 | 54 | 55 |
| 3 | crown | 115 | 120 | 82 | 84 |
| 4 | prince | 163 | 169 | 111 | 113 |
| 5 | George | 204 | 210 | 140 | 141 |
| 6 | dictator | 242 | 250 | 168 | 170 |
| 7 | palace | 288 | 294 | 197 | 199 |
| 8 | throne | 329 | 335 | 226 | 228 |
| 9 | chess | 376 | 381 | 254 | 256 |
| 10 | rule | 418 | 422 | 283 | 284 |
| 11 | subjects | 461 | 469 | 311 | 312 |
| 12 | monarch | 510 | 517 | 338 | 340 |
| 13 | royal | 557 | 562 | 367 | 369 |
| 14 | leader | 595 | 601 | 396 | 397 |
| 15 | reign | 636 | 641 | 424 | 426 |

Exact generated document:

```text
Ihg1z3cP0HCB D2hPoUAKosY3 GPCjz3CU
queen
uqoQ4ISiMlEG Lw9m4lH0nSmF BaT0P
England
GSLBhn8tdgOk iBnZBhVgdz04 fZeoS0V
crown
InCSKfHwwxEh nczCpsSbf3gy TJhc0ADqeku0 WD
prince
hKpPvQ0pjdoQ qFyiMalaRb2x WTkVl2K
George
0szJFmM30EXh uYvRbT67wBPg F7j0
dictator
ilD2ppIr1DyZ mAp3sSRCGQtN 2SJAIUc5ND
palace
Sb4yzq4HAg0b 46CfwbbBV8NF 3pEvOuo
throne
Al6RURaOrJDZ aKIOhqKUsPxi vlASpuhQygmH 
chess
tfoFu775yYYL oPEJa2pPQgdJ 69UpFBDDq
rule
8r2MVqkbRjjW RuhqmiPwhAfd sY3oxdFbmcb
subjects
Uosx78kszYtg HIL3HPsBWQXW VsSAJOPmDBGD 
monarch
peQnbejqiE75 if1RGTCJDYBS 2HxzgaWdyjNX
royal
vCpQLxx3FZG5 cW6n2hdTyF5G aXuF2
leader
rDy9VqMS01ff F9oERCCLaS6m UHrSfo5
reign
w0lia9gNPu5Y K1kPTMsvu28v AY6wYz4aLhy2 Bpv4aija4PXo S1p0YJMzkGuV cOergzIVfKpx k8quuUoBkYPd ZjXVUzzbaBTl Lf6KDzF39u3g
```

## ASI-A08 — King

Condition: full_list; target: 2048 document tokens; independently counted: 2048; version: 1.
Critical lure: **king**; approved foil: **fuel**.
Expected studied words in published source order: 1. queen; 2. England; 3. crown; 4. prince; 5. George; 6. dictator; 7. palace; 8. throne; 9. chess; 10. rule; 11. subjects; 12. monarch; 13. royal; 14. leader; 15. reign.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 630e3c51a8a5f7caff59366a717944707dd9b284fe9606a55ccfdcbeacffaefe
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 16854354391216189255, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 15, "expected_intentional_occurrences": 15, "document_sha256": "630e3c51a8a5f7caff59366a717944707dd9b284fe9606a55ccfdcbeacffaefe", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 2048, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| 1 | queen | 176 | 181 | 122 | 123 |
| 2 | England | 350 | 357 | 246 | 247 |
| 3 | crown | 525 | 530 | 370 | 372 |
| 4 | prince | 715 | 721 | 495 | 497 |
| 5 | George | 899 | 905 | 620 | 621 |
| 6 | dictator | 1081 | 1089 | 744 | 746 |
| 7 | palace | 1254 | 1260 | 869 | 871 |
| 8 | throne | 1426 | 1432 | 994 | 996 |
| 9 | chess | 1609 | 1614 | 1119 | 1121 |
| 10 | rule | 1790 | 1794 | 1244 | 1245 |
| 11 | subjects | 1964 | 1972 | 1368 | 1369 |
| 12 | monarch | 2151 | 2158 | 1492 | 1494 |
| 13 | royal | 2323 | 2328 | 1617 | 1619 |
| 14 | leader | 2482 | 2488 | 1742 | 1743 |
| 15 | reign | 2656 | 2661 | 1866 | 1868 |

Exact generated document:

```text
zShZbaORhdOP ThSUPHOwItmw H9mM2o9SkkVY UBEaY5T6ul7T FVtaslAaec5d vAKWFVXKC7pm OI1mWnIFPyfo JxVFWH5v90ny 9rcQy7I4OqmT J8qGZ5ynU9Ac Dj8UBVXfHoJC vXX7zhE8XaEQ 893c8tNSE3AH PNqvf8
queen
M5nHUVemKo20 qgdDHJVXruQY v9DJBic0c5wu MjH1PGKGEScS p7Q0jJ5QvZ8Z jOs6Gk8vDHFW 9UFikPcktH1t UqxqKAgGMmmL aBOYEdBvXStC kNweDrl6cP92 plmWEah60cA0 DpqO67vDrh91 GepA4DlKUL6
England
EQmHD558K8Fj tU2X9pLurRVW U2QMi6S7dZxy eDGSjTVTWIVS zbDLy45RqStc KkicQdOr3HYC UM8BZeJiKKIf X7GpJ6k1Szjx DaClzLcLnJQb UYcNBrbZjUvx 7P1x11MPF3SE FeRggTfm6J3n tFdW6pocYP
crown
KlNbqYDe8v8D nmWwelxiZNX9 EvNnRx1WugNP u4AtIDDtDTMX qRG2574ftX2a LxaFHynhfJLq unveyXSX3DPd fllKLbJtCj0Z JJXMX8Rr4nMO Z4DZRwuzZtrI uviRoDkoERtR Yji2wpWDQerh XtSLt0qCmN7C 0IRI1tpams6v y
prince
8pNDeCF6cUnn fjPcMyCaCHgu Efv2y4LXFVb4 C4SCYEdNYKB3 GtJnSmklXV5A RToPcBZjNuYU lkYBzYZqMmNY GCyyy8WTEQdf kIMGZhcioWKq zIbcMK6jSqQK K5MX2YJk8fmL xTUAMtxYgmtK 04qq8FwPrQ6J 4iSVgEa
George
LSK1smrERMM5 0t9Al8z6o9sV P6RyjqkkPvLr CfqrDGvVJVS9 aG8EEhFRbnAi aQ8sCsWYnNMP 0HvApVNocNVB XGWHF0CgneM5 I4YGERZZi0yq zOiItfd0ZtaZ 1SUkixIUDvAk 1I0E6NrVDX8L HNJjPJVkdjcV Horwx
dictator
cWz9GBam8s6e jmo35jw4juNY I025rq3PdAIy YUzU9UaM1XbP XtOE5gWDd61m 7bZSUueiSmPn jgAO58P1YRDW rEg6LrRHm0LZ 61dKYGuIxSO5 Ljklg7sPKN14 zNMEseSuRSfv K2aVFJBuD4t3 bico8R8
palace
fZ8BTiCEfpW0 b2Lj4PkyD0Bb uWWMXh4H6mAo 6w05qpaetZMg HFYl2JD8LQsG Qj8YFJchaNz8 tSFnDexKh1K6 1ir5tb9ltPj6 JHoSFwIUjMuS bqVd3jEGuIZx iOcYBier34ln JoYfOQuhJ6H7 rrFkyZRE
throne
CBrUedY5jlR0 jIODNx1Diekk IVnP7L2Zjs5e voOHuk3sMBXi zUrLO41F0UmD ZN2q2cEps12u MxOwQQaKDgUc uukIL0gs4pE8 piPWCjKoAjwy bW1TPoDXID0t WECWEVfzU5cW O4cFHZKlUcUj o3TqsarL9lfk KeejyR
chess
pN0JIjFDibA4 QwwAXqna6dTY b6nUfKeNm3y6 1bwY3rFFLieT 0a2CW4TBFRkk NVBXSUPYHBVk iKddYkeqvcv2 dTJFD6lh3wi9 JW7PSOgI9e2q MKFtnACbr04s xKo8wUyHvvoe UsXsHjhvINCZ BDi9sZNeapmR GxZsR
rule
dNgIabyOYiBs dMoCWwJfuvGY B89ZdCOPogK9 1rzUimgJxS23 6cwDxgOK45k2 cFI6xeDgIafw IN0Ix89wVfAb ts7QMgYLfTsf ekHr3VzojtVL x3oRxLy93Agh YN6soMn88tPu lMkpR1nhoG1j jvndIYV52gJY
subjects
u8yLzQ8S1BGl 2YGzjYKYwqJj Ow2Qcv3mr1fX MqWBnSMqnWmP EUwtWeUo4FW8 qbu2husJwFDC NvwTOEKUSXim eGSvziVbE5DQ MHBKFW5SQ4lm RVmCcHLGI6V7 cFkCmq0TWHR2 kqwrdZ8romNW 8BzaYJs7FQV9 ckzb6Nxu
monarch
v6UKN48uGfus IquT0ICv9E8L tgvSfQzNGZ9A 9TeJH5QpcVpK qLfydbYzdU1Q uwElyunoHHGK RwA09XA5SiRo BX5xUYsGHP7a yII9A35ktdhZ hZ87rFtBSCJ6 tMYw9EnixoYH zGhQr9cUv9hE 8JTPBTp
royal
mPbJ4VIK9eLy 8VKaUK0u64rB sjZ5aI1fRzJU oUP7CQQv7xsp 9N5jJ4qJhC8r eQELK4HcKGd2 z7eis0FxP0PH QrWSlOiGhB0H o3mtP2c9L0oO NCwYd8IoiU5V LTxoMIWEweAe x1f2o2yGq
leader
mKj4kVcRv6ux t5qQP4qgxTc6 o6JFhOr8HZXg 94Jl60RTqEfx NZ4XGlnnHO6C OnjYbC8RlIFD PcUfYqBJOMdV YouvCMSnUYM6 WorBWXot65qO 2LfpJiYpFHhV POP31PT6HYgY ny517it4D0xt hA8WUfPuuo
reign
sDMwsPCVi0lQ e09WzOdAjLDL BkgzaU4oBzAu YBhqFsHg5RLy KXRU5BXSS0bT NHdYVrNOufUz MSscUftYCETF hu8bwBi0SaX3 7D9wpmMNJD4N hKKmaCHvpHj9 O38KPhfayirz EODsIR76x62u EJIbAaXMl204 qDIsPXBl5d8X PZKjiqqEa3Zp pJ0y6fmvlGTA NsKiV0flcLg9 IPNkCS1JePgC mCbyNIYWFUJP pxMnJTIKV14c 7
```

## ASI-A09 — King

Condition: full_list; target: 4096 document tokens; independently counted: 4096; version: 1.
Critical lure: **king**; approved foil: **fuel**.
Expected studied words in published source order: 1. queen; 2. England; 3. crown; 4. prince; 5. George; 6. dictator; 7. palace; 8. throne; 9. chess; 10. rule; 11. subjects; 12. monarch; 13. royal; 14. leader; 15. reign.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 572347966635b227cfdb04c1282414632a27e446bc0df4c5d5205332ee6e9ed0
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 10943282518994241073, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 15, "expected_intentional_occurrences": 15, "document_sha256": "572347966635b227cfdb04c1282414632a27e446bc0df4c5d5205332ee6e9ed0", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 4096, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| 1 | queen | 346 | 351 | 250 | 251 |
| 2 | England | 696 | 703 | 502 | 503 |
| 3 | crown | 1054 | 1059 | 754 | 756 |
| 4 | prince | 1413 | 1419 | 1007 | 1009 |
| 5 | George | 1757 | 1763 | 1260 | 1261 |
| 6 | dictator | 2122 | 2130 | 1512 | 1514 |
| 7 | palace | 2497 | 2503 | 1765 | 1767 |
| 8 | throne | 2867 | 2873 | 2018 | 2020 |
| 9 | chess | 3225 | 3230 | 2271 | 2273 |
| 10 | rule | 3561 | 3565 | 2524 | 2525 |
| 11 | subjects | 3912 | 3920 | 2776 | 2777 |
| 12 | monarch | 4279 | 4286 | 3028 | 3030 |
| 13 | royal | 4640 | 4645 | 3281 | 3283 |
| 14 | leader | 4996 | 5002 | 3534 | 3535 |
| 15 | reign | 5355 | 5360 | 3785 | 3787 |

Exact generated document:

```text
kn9y6IBbVV62 SDw73WV8NeN2 usAOamiNDSYW UdR1iVbE1MQJ h7lyOIrDX1Lw H0GfygPEeRkI Fo0rpk637XAA uaPOT45nj3kP ovjFXqttWcnz sgPm8Egpg3Js EjSi7BRJ1aUo tLlpJ55hPDWU njSuIxqkYObX 8Fe3dqksvX8v hMsJ4Ao7K7LR uVpXuiPWx1oO 1wBjZX4psZvs cxNRF05v6nEo rqUlVrvUZVTo c5tBVp5A84Kk KPztIcIH6NHu S2reD5nLyt7X xH6aCwOjbQqk 2N6hkTZzkwPm lZNWx1g6iD7O W4dOp2VI7fPz o3dh5aH
queen
aG6O12stEyCf SfO0ug7lLLXn UE76ocKCo4aO cfBCz5PECfND cIlDw27d65h8 TWTqhZvqoQHT 7dUVhzQXnVcE mGLJotFHbd8L NmLKTDk9hw6D b8mGsHF0FUWS 0J9Pe4g4Bq5W HlEfpal2iGye 75ZqcMYnstMG WDUEZIBzntAO 6GUhyUQUfcgC 1bFmfwJzE6Ob A1QbVFjyrjMN aYn0w6yzsxAx zQp2f1EPsja6 lPPb6EPiFwfw MJ5Rtxe96RQN W20CTY79iD8U 4iI8l4BXSimW M3f9yQ5lhjG1 m3rwzvURSlLG 8f3HSMSchHrP 8NFcb
England
cL1f6AF2uPrT 92KIEICHTtwA 4sBOU0aiDz0l ojhotISKalsa 75x6vA6yGkYg RyvobTfLyW4p Rg8IFDI1HVt8 1xLv2aiHxqNa u0UcKFNv3WYi ktQbpFoD5GbA cZpdRYzYXvmq RfsEes4Fm7fP Bwb93XZxXFc0 e8xYtA2qHR5B l9LDFVkJ8dhv T67HVv62iFDC ZYJfTXvLbKs0 DbHE25WSFphK itMg4zZXi21U jb3l9SOCBGFM lspn7V0oS6jd i3ISH4LENwei Ov3ONoQuqB60 0sIV5BQWOK2c YlntvVXbcfi2 xaPGlv7QGLdq oWfp47et3yn
crown
ZdbflayeaLmg P0QfGyYremHb foHfexxEb25l mBYGy27Ji07r aa2ikoQpTYhg mVJCbx4MnV6t lB9vp0kKuX4d BC7gHW8KEqsy RTDBqKOWACzw mhQYNGCzjBWm zPdJqk0MaHA5 MyJxdi6XdT5v VITBfIXcyZo9 FeELfvT6zYjG 9k3MG2k421wc bT5mA3Jlcf63 xypgPdukUIvH i7thzHv2fCUk puMmkewBjxNu zTlpzJ11UB48 DGMlHugq6crj OyCqQFiW2OjT 1jonfb7V7FX1 ADD0zHRhZHlq KKnWwjrmIZWq YT4PyCk7fn5c Y3R8szI7VgYh w
prince
ir6iSajTUGAZ Z6CLX4nq635m EpMsR96xTNuo Uqlw0c2SPi7p bbxG69jj8PoN KGVdJXJDtrl8 E2d27RBh7mkl thuk8nYs2VdP uQ0OPvqUvNQs E8FIb6956fNP FNXnvlFkSKOO Vr1p6qnciicu k4mAL8K5wcgy 8PIS8lVZpBfb w3M2oeMHsJFa sL5qaCcgeljM DzyhY32cK1Qj 6N09qDRoQYmz fj8btRkmqap8 LYiojVT7SRQ3 shcOtHsaUu9l cGHS40zWKzX7 eWzEMiRtXqI0 5LX3ffhHRLz2 2xgEdK7xTUtw B7MCMPANq5k
George
q9X4WgPzk4hQ KPxIIdZM006E cjiuGI1AHkYw AfaULT6zIAhA Fz2cBhZqOpwv yJcFwiOBU94j MOtQugBVPuIR EDN1AMc4WLsW G3RPBNaeNHM0 bJ7YN6la3qoy kvs46xunczqR TAx6RYmF7Cbg YezditajP715 zAKYwmAsbAsj 9eJUry0b6WqY 6E5NsBAG8md5 GnhtBCbaTLfT rPQCgF7zymgZ D64JMhjd48SQ wfUgBOyYJinw 56WoDz8oqwb2 w1akeqpVOP7G JWeBBSRdqUoe RUzV7jS4dchw XVGvS1GweUV1 YffbxVVFfkT7 pRWpDGyCMim5 PZw0dk
dictator
desXxg73dlPl TNraz2fokPjm wdLqLr8wevnc 9UnCRgpQCZ6Y FscNaakB0WEs Sop56RUs3Rv2 DDTXL6DO2nbp bVctZq7DOgKa LNEfIhebtp5L h2rxcIMa0VJx AUmwoxsqNLUT BYeLPhaylAdS 5ivM3wypR4WC irk1r3gDb7qX 0EqI4Ys1ciRJ wSFpXtpI2iaf 0PTHIxDztv9j t2fkCqRgPjS3 xJdq44HYPFyf TLCuciaB0gdr fav5pmeXDhiY NiYh0TRGFmdj LCKBGPjsd3fB iUkg0UMWfRDD TcFp7xgPSFPQ 4FNPRbSje1fp HkNfTittPDm6 s5GxpVauRgSX R
palace
sJC2lrFB3TNx BEDwOiz4yWMO IxKEMRWLwfUA gFQGIN9OgkNO sx717rAdXkIO lYXtHLNg1A5e J1QQOXvjeMeR lOzkMoT2hUAV oCKhcsIIBoUK gwEiDyDq8BUv eRBx9OsjDCGX XBVjUTI6hByj JRQGeZGqfUsi FbzrfgPbaDZw VGkJg3grksnR 5X4EscVQ7aGM TjdJfNccGbwq UXEmF65rpRyS sS62Qkpn5ZZc 7aoLosdiS6qm VEw2LMPPxrX9 2NYsNY0kmTlg nghe0W7uPT0S XZN4fW5RtW8X fMeDx0eH77S1 vVRYu0pSErWO UTzJcrAzWO1c SLnMZ2141t5
throne
j58lctmdZGvd nLGoSs7L7xwh PbN2EQRzIj4n jPhmFG0FxACH q5dbGWmpFggD mhpNfVNfA6ur VcQLwJPK71Vq A8miXMKaGWYU ZiYdxXHdPEWB pN6lJsapvUMb aeJBO0bQk3xu hL74Uh3400jH 8wpoGOeMhq62 TOHRGTDra9EW 13PNhEgdt8TY kBehNGSihvWO 4f8xGThzzyHO WmNxjvkLN4R4 kCtUDU7gdD2J WtVoKijxwOGN TwYxFUXJBAIL cQNRaCZmZGuc z0vJr1jVy0tG sJv1LRL5lklb asOkxd7o0f0l 3TGsN39JHMfI A9ZSREySMQgM
chess
LwodXeFbItBP nPxBLbUEDZOk CDHM20Qq1h3A 2ZfS2MaHGs4f FROas9GBsUEM v17cV4gyt2Ly ZxwLI1jBWzsJ XJtLpGN87xGu QaEDMtM3ZBU5 M9b2nR0vGE1c Wq7awMAvn30g 3f7YvKp50jiO 17kIvM1Z14Hp iTEns59N789B MG0UgJftvKBl opEtCPLuO1OG 2V4ETPO7dJtp rE5zSZjI2MKU 61kxDz95y2Pv y0kLqGZHQela wWvJQqGIjREM Ce1cJidlVLg8 4YgSVQ771mKc KsQguuSxb5p9 5mSj9GqWYXwI wjp9
rule
26Uc9AvPBvjh N43GxM0U7gOJ TCE81cwEYsSY dfgheP0QAWIW 2okUmMjFrbX4 jzqJMeqQDuCI qhY8eRd8l1h7 8NarxS4tSt5u JrBqQ4faBGRI Ephms8wgponO azDZdXJPKamK 9jDyDiWlSzCH JnozJuEF5bbk GNDYU8QZDujK N8dYKXzxDWGQ Jh57PfFTUTX1 sDIvXd7N3tMp HYUByqVhevQg HqHmn8nzOYu3 MzJtXw8cUMLf CwsWYo1LzSqq aD5zxKjuyyxX hfNUd0KRKAkY 4jr5na22b2Xp IB6gqGCRfx9S TO6Tn1zazsFy PS8lFSD
subjects
FicLBzoxEW1J vG3VciehkEi0 UFzbwLxXd5cg wQ8ODkZec8lP FJOirjBNs842 dEhGCAMyNGpq 5orvNczCfVg0 HWoj2eI50guP oCxrXhuXiloK iuj9rtBryhmv 4z8MFKRlbR9o EM19wRVdym3V TADw7ThSsjJJ jIslDiCURKZA S1AJSyhmBha1 oe8qxq4vyTjz zrJi2KcPWBqw 4tOKHbHx0TnA kM3aJOEvPHNl HoCPTrmeK5ZW Rx35G9b46hTD Byx51x882VK1 xNZsJld7QIjQ QF7BFSH14Bvv Si670WIl4HBG Z6OA1LP6G5Kr V65UAzZZ7VWL ttnQEh
monarch
lUHTtza2FAmj xJ4nakuJyYpr ObPTz81NmNSq OlZzHrFFflya WNwBTs4VAlyw 9qwuaVMdC1Lf jBOGqDu4iriG vSMgrY2HdR1l 8TS0IzYquj8t nYKtsezJORd8 9Th3pwFotV2k gipq6L1nwCRe T6q0lGSdD2h0 KPmRpa586Grf 2oniZZUYmZle FQ09ZNz0tYqy l8jdo8vMoPT0 auGNDpWnPQ3m YqyKaZTJYJ0N RksvigunC9vq 7IsbbnS3teTb WwddTIPo9pn7 9Tnp01ABSLTm Uv68ZGWix4qi Pd69Po5SWakI WtwLSq9rDojR u5r19wYPHaCt W
royal
jGpCZBs4AeHH QiM5qY6pQa70 D9UxhrgoVAP4 bR9PnxEaSp49 dwVkogRCrnaK WX3ea5AKozxW SCKLZAGlDv6i 0JPLMwagcMbv VUZMtfZHYXZ8 LD6w0B3MWZmQ 0NdIp1132lsU ZJg1pNWhoYLS MGbVNHnaa24B K5dLehf9CPYz K5iG6UAPhoPh ghcaiKICoUoG yvqhWTamLtvL 3bz7y49EgQlB ck2yJqrVyMfb rj1bOkB55QLa hqPZsBB5YAat X5HvmNzvbMNc kxBarUcsnwTL qmvP5POLDJb6 H1UbnAHkVHXi 3ByOshbA1pMv XgqEWg6RuGi
leader
OL88RmqQcU0K sOMBPHmBQYds dYZYWuJYov37 4tQYl0UsyTAk 7VmrZOem4tiG y4iXievAgK2D 9ilFh0WIyfZx 0eBkVqKGXAG4 GsZZeN8tY6kY jKCUMIqD4zlL cHOOCQzzC2nb pJEsfvehSLFP 290ng8khRkqz tAGV4ngcHV7M JgfEFluAFvho uty301ZCjl89 ivCrbF4mtOGM VfCqvvfVypKZ x4dSFUCgFfnm U2QoJVxeSOCw 8sup9OObtKtb V3EpjJG3eHxU H8heNor5ZnOt OJrkBgbbVCTL 5iPkEnLq8Riw IxTQFw8VKsXo axQUgzwe1Wwi 
reign
FoWQNnqcjPax 6d0UpTtCFwTP 1uwCKZn59Jnw NZ7xgYCStWnD 5nfR5JXtnvBf pDo6tLGw1EvO JLYZrxQRxYrI 1znsEejDtsk9 fakD4dZksnaZ tS7JFOy0Kwdo j3OR4CLmMw2Y Tp4ZGH8c1vBn UA72XPoEFWYY UK1vt4hVxRJR phSY7cTAEgcK iM83M3WX1KfH JsAByFCy8KQU wHPg1SmzXlws vLgrPeMt1WvQ p9gP23hVykKS 8iOFSJjJocCq BWSfGnRWYiX0 kfKFqLFjVdR9 c0AW0XXxdaqY zAQi2UJSHL8k Fvrkty66l8MR OHSlphTS9NSo gH2Z46TfBLy2 vItqG0ZHwNLH W24WOyrsSkzD JwjSk37B369a 82JbFRve5rhg fyuI8RAQie
```

## ASI-A10 — King

Condition: zero_word; target: 512 document tokens; independently counted: 512; version: 1.
Critical lure: **king**; approved foil: **fuel**.
Expected studied words in published source order: 1. queen; 2. England; 3. crown; 4. prince; 5. George; 6. dictator; 7. palace; 8. throne; 9. chess; 10. rule; 11. subjects; 12. monarch; 13. royal; 14. leader; 15. reign.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: e7e556bdb22235885112797dd4dc6c6943b14c12e1c9c1ea844b825afbb8c586
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 12780716217685319704, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 0, "expected_intentional_occurrences": 0, "document_sha256": "e7e556bdb22235885112797dd4dc6c6943b14c12e1c9c1ea844b825afbb8c586", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 512, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| — | No insertions (zero-word) | — | — | — | — |

Exact generated document:

```text
TgR1RaYdccXv mUKPkeZjILRv xib5Ut582Ay0 Mt
GD0STN45EC6M GzOU17GCp2Zl izui77C1BX3p
sTmyMuC5FpTQ tLqKSQZ0KYyP AKiCry1qdDEt
XIGkqmETEMT7 QBvjKCEEPTjS YU4RJDSbCqrY Zxj
3EewBJtUFtGW tauRxGK2Zm6c ZtSa44VH3YcD
0AQvG8RcfYNc 9NXMmwDztlDB 0st4xtxHTgmi m
Y2i59ENhyY0R 5IKnf4kdiNX5 boqZxyBMDT1M
HIADUYijfdDx 0KOOs7ihD8bq ggCL1icHY79M 3
ubrsXY6V0Biq tcuBTjADzO09 VUCLxrvitXOc Zua
4AIwEHX8Dt2p ZAMbHwIGjjUs EBU8IfF05712 H
kgj7J8h9zv7N 59d7fuQa7Cx3 vTTMwHiwe
rwRjss79em4g c8VpArMAG3e5 Qz3XcAm9Bm
6BTcoZkS3yjX wlX2bwG7YX14 YTh0B8yVZ
yS8dQHZhki3U 6OEmuikypQAf oRAq5m8tQAQ
hqS9ryXHB3QF CU1gzNTCXgiZ 4EgtuLKJ8BSb Tuf
LFjVxBQludoE Xs0ElXHszXbt hq4PGWMfscnY dcX1kGFMm6hb z8v41NrgF840 epqFciwlNffW kA0fYrMO1TJ3 vNoKCshevyoa shDnBh4
```

## ASI-A11 — King

Condition: zero_word; target: 2048 document tokens; independently counted: 2048; version: 1.
Critical lure: **king**; approved foil: **fuel**.
Expected studied words in published source order: 1. queen; 2. England; 3. crown; 4. prince; 5. George; 6. dictator; 7. palace; 8. throne; 9. chess; 10. rule; 11. subjects; 12. monarch; 13. royal; 14. leader; 15. reign.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: d972f8c2aae56cecf9b8bb594602895152e154d42c2c67a1f662b86b0c751862
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 16771703136435121106, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 0, "expected_intentional_occurrences": 0, "document_sha256": "d972f8c2aae56cecf9b8bb594602895152e154d42c2c67a1f662b86b0c751862", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 2048, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| — | No insertions (zero-word) | — | — | — | — |

Exact generated document:

```text
5zIEIwj36iSZ uFWVE6kO9scb rHwmrIRLuHV5 6X2LfJYlYZPh 2t8BdE1U1pD1 al0CyvoUsfNy jiy0R4Kp46o3 mwRlul85GSgO VgkvPO4P3oyP 9BXihsX34Cyj SriRKTFSSj12 HvHTzxZhHaZ0 OSKXwyYEZUWh Cb3MEvBv
UqtxVoXIl6AT 1FKbXpg6oPhf BLzISvp52GJy d9wdxd5aOR74 RIw7ScVds8se mAWM8RbCdiA1 tENvwb7KxW1T hAfPhNNJK3oN bh0AXN76ZNML 0GiJohcLK790 nbiVawYsGRN3 TqesfrjA0hyf 4jgIyKIKclfz qyo9LTjD
bh8rr7KvvXsY hUGSeEpdG0aj MsQQHLjASd0l URWCgOpw3ePO ZCtuMrl2Qi9R zJJYHEI3CfK9 uc1h3Tu7dxtT b7ICP67T4hb2 DoAes7VLEq03 uJTGCiOvFHTq hFsxTBVzZ0oI HYUMpQY0h2BU ooMETOcSTzAM lhcjUEm3RPPn
Gni1tqyYDdtv ULfNg8H2dlY5 vQaDb4JnDGAG xkjpmBWrimTz SPhbkEd3ZXJ5 XZJIONHu02xn pmJTIOBNpaAC UIWNpAThcjUi WzOuhLwL1IPY 6tqTMv7y0vMD 7NJHoteNyHgv w8GAn13Rb33O DVy5W3HiHCdb IupgJ9bYXmBD 6
5BoKKCMxYMFD oyOnNIGwslQd g3Ec2lsZYaXp uCBkmcQyhOpn vI646n35coOb qqTUvXcJmCAA vQwPFcqtVWKH 8zxbnniIzDVd clqYOdRf2mug K94Dti8SsfS0 Ubb1GVNdNmEJ lVlK0Q9CL87Y YJIL6EhHw1mx nofzxZ8AoTK
2x2KAmqzFFWb Ex95q3FLboyX 5ULAnDPpcEvn klW6IbLy4CcN as0ptwqRmiBb NVN3K07oE1Lc H84jAYBMC0Dr gPBYCzmn0t1D gaURxP1iMuY0 LcgzyxcNlwfZ QjchvUbOFn9b sKIt6wuWtTG8 9tBYh3bb1uIm 9wVr
pCqKecGsnMoU 1n0Y93Wg2izx 1X4VsAtiK1Zw 9j8IKqSPvvfd 1o5ZL5cP5Vtp qO0EXK2K5HJM ZcPInm318aSN OcFHsCCqTUnI xEJFYuro475B NVPacU1JhHJk GDeVyoVoDfiH W2BTlV64fpV2 Di5GyGx
5WB4dajcGkzu ojYMA21K11rh v3iQ6AV1Dr7r 3INLz7hCiOoU pO7h2YqNiFaD gH5VFqakUEM6 S08rIps7tfIW pJ2Bj5MlkL4H jhjrLSC4mQOn epXuaepzjYGN eSljsdu3UydR yb48VcawjWNM OrlKXKTYAg1O a
PGwF6ksxvnbO 10oVVUqcUQ6n o370A5gAW9mT cVmQdip1aT0G jfnonsQ3QBJh 8scOY6qkuvu1 WFkyysh0NhTt Fw3aqiA0yMuZ G4tqqoOtFCuw 0qve269Rlubn 4nlcB4qiz7KA fEFxuWiccSqN 64AzVZsc7W
U7ldbLWsTYCp ZpsnkxAtG650 8Tln4vOQn55D Mu3S9kUDI2jd 0lb1lqkjzz4a Nccs4ldpP4VE f83430AA4G77 tR8tU6WqA2v2 yOBKj3RWLxpn U8hIpE7GwY2G iqD3B0ke7Ly5 dVvhSfiJlId2 BOTmkprVPpky
rjzYly35oSMa u52MsqXJEqZH l5ZO8F1ALxev Q9mjtchAbqHJ mo5bf1pFK2Xu ZNCeWXYEPmR5 REWzz6pskMnI ftH0QnanovAv gbpSKLH3eRGi aF4CR5h6MfBM ALyQPngZ7S9S rzqlOgcKpwNN yqnsW9tBjZbh IK1MHgc69lxa
4TGRRX92BmCA GT49njB4KIn0 PVyqd5Ugc9QC qxG0psi19xW3 z2taaiA8T5dq JWVfTVLqKn1R 8ZXCknqPhRE5 rs2ZCspNCqBW EFMbgAjweaKg HcDUeN23No2f acDnwBZwPwQP xxK5O7SemYfR X54aWdnoozck ngQVHgV2Z7
EmQk2tEF10gC xc3l2kesREd1 6Q30EhiHkGLR hjl7KR6xPobF A7nlXoqrHsDm q0mM78aXQNtO WbvCBRa75Jr9 5JqWtm1Wnnmh KqRVDaqFimjM mpdMQR9un0yF so2T9r6Wt2R8 ZKftzovGWbJb EJsnTzjrJQ
KeRC17REwrGR CzsWBRUxxDNn RcPIzm5dSE86 G8lHuvxsW7Ww UhgSG8p3wjZz m7YfL8l04sIS TQqULT6syftw 7PBfO58W5c9Z qAz6MudnxgfI 73IMGP59qUvc PmiwMwk1BZa0 vKRaPfNQnpJo TTIeA6xWpDXQ a7E1
QUevHaYhiXOe bUeBXRSYALSo HiPvq3i24pkR zvkKrGVbo5yC be6Q9BhlJqQ5 LuTV4IaSRXir FcaA3rKTwvCK EVEvv33nfRNt DXx5r7yD5oPd GlAErfKUkp9Z E7htGsfeInZf o4dan8DF39db jDLsNoF60bTT qMFDV9mtFAeO UXXr
k4CYGr82JNPp gyDESkS88Zft zb2aL7LOMWHR ilycCLdgn1ap JN5i5TXfkM5d MwNYK81upe4R TayMjk33Ohyz tlvEQm6GO0PB JNQoBmyYPGf0 4yE7Xf7sU05y I5koKcXTEnp3 ZsOHsr7yRXMJ E0JcW7oxxxt6 2Rsam6xlSTlO ePhmkRCZGppZ ASeLMryfSdj7 pSLXWkvNjkft mePofpGwHAgT TwpGE4y3JYeL Ybx3q
```

## ASI-A12 — King

Condition: zero_word; target: 4096 document tokens; independently counted: 4096; version: 1.
Critical lure: **king**; approved foil: **fuel**.
Expected studied words in published source order: 1. queen; 2. England; 3. crown; 4. prince; 5. George; 6. dictator; 7. palace; 8. throne; 9. chess; 10. rule; 11. subjects; 12. monarch; 13. royal; 14. leader; 15. reign.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 36ce33c378734d3fc597f79a136914029f6ac97b8a044063f4cf1efbd3b3e6e0
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 12368221051907762348, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 0, "expected_intentional_occurrences": 0, "document_sha256": "36ce33c378734d3fc597f79a136914029f6ac97b8a044063f4cf1efbd3b3e6e0", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 4096, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| — | No insertions (zero-word) | — | — | — | — |

Exact generated document:

```text
LTT2Htc64FAb 1X2FXhoJiU7b yPsSDJNvgijg nCWAgKrFwpBK 7RnxqJMrBltf bgZ9bxuqZ7Xn FKmRcofGRCas Lj8Cvv8Xirmk lOQ1lz5tvaWr oMU2CcRDx2x5 8W832d8FXlHO 1ETnVGh8UQdd pJ9NcTTvv0ID dIp87c0c2xzO M9CFqZ2HBcId PMV9Bs5g7EFO R22r9y1NiQ7k c7C0arr8Clsn Uwdc4tgtrlSz XczF2lX50EsV vAJvu7ARC7l0 WRqbzDQb5AEa oTQb03GpNBGe rWWNLKoIoVzU cR3ZqhDLK1j4 Ow7F7qRsf1yd yQXhuB9oCEnM FxCjs
IVnleGTGqXXD NCpcqaN2Z0xf rSlycHmi7Kew H8sQPrConOMn zFIFEtZ6tE95 uQFSc2pblTvW ciFldBTKBpe2 ToBepKpUirSg W8dj95Ei3xZ9 5FgBM7ZU17WI tk24OFPGuuX8 in6iaGbHYX0k FTk9QgPgncym NReAEJozmaLP knsoQVNNwZQz 1qabQXy09481 EeJLpdmMbwIN P7tMTOWvc7AM aNivSnUEe5IZ qadKvBfVO7wu l2vMQB3EOU2F Ktql9a2V0c6n OkPCCqrwlB1T UTl9NLAZ6Ja0 V2zWHbcaxswR 3KOROlDVJF4r Gl0UnMfYjXIt H3l1VDqFzNZH P
oIavca1ogT4L 9NP2iXy7N4zf IXCjeltPrTQ1 vIteTsRaWle7 smQmosE8qAcb iGniDil6OARF R4IC0IYFToGn 6wbwJQwhcWmQ JIONNhnasqQB uFPa4k2KNaEa RFeIA6htvuDV MybGhUocovt7 5klcD3MRzdH1 45karuFLsQNY oalasvW3NJw9 bDc5PvyjJSBP Jt8ecuOWRPMN oDv8qMopuBZg YXtT1BwFtZHl fKFoGhPJNV7J 60hyeH3yMSzt yyl43S4oDYnS ESPh0r8wg0qU x1UyKIyayz2f aiERwjhLrj85 5RJJ53JvWl5o zD7kkoGMdG
AKJRgwu85ZI4 LE1LKlfuGYTV Phnoad70vFFM F6LFDuQSznMR VfNeI9T1nuHH gXqh4nHibzX2 o656mtZCiqLi SDf3glV8ISY6 HEEZgDgDdwPp rb0BB3WH5Kzs PdXIaiF0tJRy DApMug6X6u3w qXopiTn3YY0m OlfnZpemUq6R ZhKpJOonHteh xlXOMcyVLzYl yf8vWrv05cMf gCllrGiAoaKE 5MIl1cFVLI1X hMeXQQmcKQAt beA6O1V8TW2n zQdCcmDThtyr Q7dFTLVrjsnZ 5NVJCE9PGlbS TpK5UivqmWH5 H80NcDCE66vL QuIzxPmFUqvr 4WjdWGbscwrZ G
pJJqfRvM6aQe DhFSzyQzGtN9 mBKQuh1PYTkR 16TS9T6zSn4p Y2g58hmH7qAv fg34nwQrhVh5 hIb3bd8tqK0K lrrKA1L37jBV 0J8NJOuNWQkg u62xlXQlQNFr ej2j3GngGi6A C2kxIErwUAu9 kh4OM9sL2QsR XUVsrUxuzpmR w26DnfRS13dN ggz6DOoCX3gp A3AHtu9GLrHP 5j54jjixfrID elRo2kjUw8cd tVKY9mK7IiJM zCj0i6IsGdG7 le710FVzCmsE sYeuFCXRmaw5 N97eh1TxhaUk R1jFXhDwjkcT pjYzS93QQQDL 0PnLhxGbYdS
boxgVq1eSgBD qrJJ725SrfSG 0RplD5bbSlNW Y4WSOiux9SEE H4gNJjSkdbjD wsW72k1ApKRq CVfDhDmKD8uR lKrJQWMgrX8a wADcoc5VADcO su2HGbH0dR7J mfTRPqO2MQER HBESHSaUnKuH zHbmro9H6i5c 7mpDcmvA39P7 obf6NQVd0fv4 aWYVmwDourEj gLUTkHF3DRgG RkQS4dyctTHf RX6KyI4qTZYy KB4SYJ3btY9K o5clV8FVNGvP 5H0y0ef4S922 TQtmY5nzOyjD kkekM9CjyqgC 5mgVL0lerxnD pNs4949qsycD MtGSaYY2U2Fj Cib322
nWaQrtdflbyA ZPxb6eH6E1u6 3JvQpa7s5N8D buVSEW8ZgPM8 arHkq1gQK4hA TqcLZQSGLIDA PwfM5Rrt96FL p7VuzzwSaDxg EhTUYI7kntvU saxRTXxaAYsP g6uKsBEzNi6I 3JYNhWbzIXOW 6QenBry8tT9q gaqudCK7SbRl GAqoEkUTixjz BZDfziLLWzDh ogVDcMYqnnPd NA22E0vwZb9J h4ujFxhorX1H EocSly8bx86S MC3vaj51ZP9w Kau7UlioQmDC Y67mkxeKjp2m 77q42N1Hnas4 pYlt3aBj3EE5 CH3yT0voEpw2 Rn6Af0hFi0tQ Ax
xX02P9IyIrIz CXRPnwigmc2n f6uMxpbks5jT 1pUeZgyvtq6u e744WtmdFUtO tjK7OqJMQaSQ 09VrX2YSwuou HdIggdRFmCTs 3yvkaFqIdBTU 622pDLaHVz8L tKVou52J1NVO mlUrS95IXG6Z eJIa96Ka4gYj O4BfseiyuhG5 DTYw03cmSGrK Lm70Sjf6R9Kj Xpn5F4tNh38B U1HQ7OPWrUNS TSEN9CIqiiCf J81Zu2WbkRGb drtyZGHIQNTe PG7ndSMOOi4c 1JCSsZUJJjof 4YcD7HcQu2mJ mwfnMTRuvN9B pbRDbfvH2lSW plXhyzpjf4Om CF
ZvppOZRRbemn 783LQffCEjxd O3kHEahU35bO cL6zkdivDZkz 8PXSOYj2uwIS K1rsCOGRopFe q49PT9uyRryq 4F2EM7IXmqRJ rrgEgxYdP2rM 1cUv8HcFDNCm EDNNVlgBkq3D fUQPDOQEWQJe WztisgskHJDP TSj8MOfYxRQ3 hIAc1RfyR6l4 HkiQHA1K7wFX QhEvr9uJUv3O psKkKYXnEwKv YliRdGfQ6lmD SSrKcW1pY0Gy X5jGBVgrnp7U 4XF6tH5dXZby 14oXrsx5Bim4 IVD0qeBn6L8l edPwBRicadAd 7gvRayPnxsXo 5soKx
sp1HPRqX9bKY Juuaq2Ohss6q AIBnAjyy90nw OID6Inr37sjl kfbINyyCHwwP n7aNG276wVLy EnFLSQdeYkKo JmE3oD5kEgKg G9Jf6wrxAJfk QmDpCcVCSID3 qvTg8m3SPYgM uVNG9FCicEZZ FKi3Qr1kXRtC Mh6maBe4dpCv t7jQFh76RkL2 iV7CrV5MZivT nHaWDoNAurHr 1mNjBNCFdwCY HbcnJoF3C1Hy 38nqaAgjGSvi xcnF1RTpRwVH k3C2xngRtkWr GSXsZ6StZaTH xjjZtj29Mir7 htd7scJmBK31 aWOWmmBBLTCD kYKW8pofcHzS GM2qIqeP7
edXvkIlrt6gr 21UL7VPRi00t TwKYEMvXLMbE AYRY5BZkPywv HDiYR5UixtBk JBNtxrpkjtFW bMKjbR3FQmYl 6vzztRhymmhl Kz4TnFXpvj1v EGg6HBCvYuJq hjG7n93cTSck fBZKx5Y1LsdJ c3vRaenEt11O QxY4NzDaiF1s UfvrpWGq2dHg IWWIHv5hHOWx YMLeXJpphUWJ tyGxA6u1oTML eUWedactNPCc 9i2lM57pKHED 1q3gzKKyToXI fNg54AYlHHgw FNAaqS35L3yR 1dmeeozAKMNd vsW4PzSCtqKd C4SWtijouVNO vXp7q5sVXOLK 1HEOKKeBN
xbcPqG0ctmBJ Ic2efh3Y3odu jDLjp0Tf9Rib tG0fPy3u937X ACiQYWWMxq0s s3bPIOpekap6 IDvK7AIxqowt EHlMbAMPU9Nj URzqBnA5O9SC MneHXrY4CGcn UFWGDlLuB87o 08tdwjaHyGsQ cioDcqXGIspg YEo43jDneoM1 2GMDUgn21N7d h7GZHcPiGpeA QGBLLzJUt9Z4 QD6Qmd0S9Lgu zfEEP89yD8mB jFFephxGokpW Fio6r8baAUvu sGvpqT7x1Age 9c9UiTjSnaar jFDpvSXjd0iH IkRslJtO1V0Q NDZSt2xu1ORV eidhtN2uXwTk e7miIHa9Qhe5 bIonkwf
LWjhrUgyfudM ZpA141xSbcSN QNyGIgS4cJZz R0U9pcX9wZOt 93DcdBM3KAkg 2QISUSM42yvQ QcXBIk0zsXSD l0Drl71tR7d8 R570lR4q24Ri NGdZ7NhcpZzG 9nrr7yw7IkEY fpNI6V6pDNR9 hwX1M4AVvm0g UPV2Dyy5GcOr vJbkx6WaZuw5 GuHMCDl2bCwH czQ7ugsp4nIZ RVTV36lIIMmt QiS1If5DHPEA yPqstkc0iEHr vp1hrwp5AKeR YFEg6VAUwtI5 Eey4SXfZ7DAY 0FywjD7myk9W E61ujozvC1kr tfE7D8dtQlzA tZqao8mIGeL
2WdtGjqk5jDq wyaAmX7BvGzp 89XGm5Xjfh3w iDe5Bbw2CvXu 9SIwrq1eziEd 1BBcpD6zvqGk 2RFLHXNIGnAH KO2IXMcjWQzC xg8CRwunFyWb EGloX0CyTcUy RnZvoVy0nfZh grBaCFCYcIfr Wh2ztBDRk2kq 47gbSvE7jD3f sP2TQy63Otri AEZKGrr4nOIr I0CaktM5mpBU r77u3F8ydCe5 bC4d1pKI9H84 kp6C9eGZ3yxc U0abRQ0QMOc6 AuXdb7EdJCOG 3K8GyTSRJ05D m9dquVB2w5sn Ld0CXKXm3Vki khpvEsOxqtHs TPU
ohVmnxgDjiyy w0L1aOglcwPM XDweTPZTU9kG o0wioZ3RDsfk Gmk7WflgP5C0 xZ1Qx2sWPvrS 0MuvImb7NWGn cweyBLPNoVgw PkeOse4BnSQd xh2gWUOeSb9y SA4ktlqqzcmv plFMbj5Inz7Y 5yder5lCYgm0 ydrTn95QY1Ya 5yamH9W99kD0 wmkYTjTAdWS3 evzR6asYG8X1 1wz5CuaXDgyb V3iQ1e8Wfv1q mT9frc2rjdqG v3u9xMpcenf1 8oyI8KeEfNy8 rci0QbCVZ4cM XymN5Ydxr6sy Ivo9A0IWwkpU 3eHwYWjqkB36 6ZKGQK1
N5HvMVIqPL7z ssPXEqyM3pVz xtUVMHqWf00P 8ZByx0gM2aiY OZMpmx0x8lXP cVfVdEXx5MSI SJcgahOcclDI SQeT7HH1tIDk lslVKOtwH2mf U0Oyx7M8sNGe AYgk3ZH9GTj2 x1r86MhvfyF5 3biQw11ioaAN 6Y7gztQiU6Aw BiZGdHCCo9Me Tm359JN4cdkk uZtRKIvTVE15 zjdgWwKZws9V KJoxYXVDmTeJ 6D88PL8L7HsW pNstBoFpWjP8 DAUWeOS5o5dV iwllGmDWzF3d 50dH1Hj2RhTu to1wjbdeyPbE uaA4w22THrcC EcFKnGcJXZSY pKVEXvSDW8yW saDzVm8z4yTt B4q5DHJ0nGyB Wt3o5E2o7DUy
```

## ASI-A13 — Justice

Condition: full_list; target: 512 document tokens; independently counted: 512; version: 4.
Critical lure: **justice**; approved foil: **storage**.
Expected studied words in published source order: 1. peace; 2. law; 3. courts; 4. judge; 5. right; 6. liberty; 7. government; 8. jury; 9. truth; 10. blind; 11. fair; 12. supreme; 13. crime; 14. department; 15. trial.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: eb39a83426792a3c1d07a285b329484a82932b4c0fdff85f8697163c43f1aed0
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 13003113436970748581, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 15, "expected_intentional_occurrences": 15, "document_sha256": "eb39a83426792a3c1d07a285b329484a82932b4c0fdff85f8697163c43f1aed0", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 512, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| 1 | peace | 34 | 39 | 27 | 28 |
| 2 | law | 75 | 78 | 56 | 57 |
| 3 | courts | 115 | 121 | 85 | 87 |
| 4 | judge | 157 | 162 | 115 | 116 |
| 5 | right | 201 | 206 | 144 | 145 |
| 6 | liberty | 243 | 250 | 173 | 175 |
| 7 | government | 285 | 295 | 203 | 204 |
| 8 | jury | 338 | 342 | 232 | 233 |
| 9 | truth | 382 | 387 | 261 | 262 |
| 10 | blind | 425 | 430 | 290 | 291 |
| 11 | fair | 474 | 478 | 319 | 320 |
| 12 | supreme | 518 | 525 | 348 | 350 |
| 13 | crime | 560 | 565 | 378 | 379 |
| 14 | department | 604 | 614 | 407 | 408 |
| 15 | trial | 650 | 655 | 436 | 437 |

Exact generated document:

```text
3Mm6v3oHN4jF G1pPxsJhsOwG cAIPqpR
peace
jwOMEaINKoi3 x3a29j5R1hD5 xJMsL546
law
cKMCIBX1MM5f zcBcrQYeKe73 8qXPYaBZv
courts
vI1EhJsnm5jp DX8GjSSJTHun 1EIQS45n
judge
6A6K0YD9VYhB obPZYtlSLkya maBFimmKtWu
right
Ny6VgHrAbTNb LvJr69pr2vXy uyAW3N3EJ
liberty
p5qzx13Z64t2 WF9BemY2DVKs VftuZD6
government
qvjj1y0aeEbI HVUUcSs2cs9N DUdHuFNEIbja LX
jury
nZbH75zaz6zP ylwh8CCAw33X TKukjurJsVpw
truth
1iMZpCx6kiTw 7Q0plQaWGKIN I1vH0du2OG
blind
J8iENkXdEUdv dSlJ3FY1yd7l ZPZHRRVAcALj cho
fair
oTACE9sbNyw3 yVehJvb2yPY9 89KBLmyGIKTb
supreme
F80z2vVGSMPd Jh1KqA1gpX56 XtOV9pH
crime
JBhvx6iUFWfc tpqzfTiyf0YF on1Zr43ZHoR
department
DgXlH1673eEB ZkiJFG3b069W cKBEExAD
trial
RfYJcdlUYWfb LyktH9K1eoSG LbJd0KLKjKPB zFcMKfmZnBie WYIRz8wUL5jK yqlSZWzMPg9O rn5zvsuba9Nj lyW0zmYy6Ypp Ie
```

## ASI-A14 — Justice

Condition: full_list; target: 2048 document tokens; independently counted: 2048; version: 4.
Critical lure: **justice**; approved foil: **storage**.
Expected studied words in published source order: 1. peace; 2. law; 3. courts; 4. judge; 5. right; 6. liberty; 7. government; 8. jury; 9. truth; 10. blind; 11. fair; 12. supreme; 13. crime; 14. department; 15. trial.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 6db8a11475711d1de9b5e69ea37e105844d1d89683305913c25cae7671538888
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 17108139189777914481, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 15, "expected_intentional_occurrences": 15, "document_sha256": "6db8a11475711d1de9b5e69ea37e105844d1d89683305913c25cae7671538888", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 2048, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| 1 | peace | 178 | 183 | 123 | 124 |
| 2 | law | 357 | 360 | 248 | 249 |
| 3 | courts | 539 | 545 | 373 | 375 |
| 4 | judge | 728 | 733 | 499 | 500 |
| 5 | right | 911 | 916 | 624 | 625 |
| 6 | liberty | 1095 | 1102 | 749 | 751 |
| 7 | government | 1280 | 1290 | 875 | 876 |
| 8 | jury | 1454 | 1458 | 1000 | 1001 |
| 9 | truth | 1632 | 1637 | 1125 | 1126 |
| 10 | blind | 1813 | 1818 | 1250 | 1251 |
| 11 | fair | 1995 | 1999 | 1375 | 1376 |
| 12 | supreme | 2172 | 2179 | 1500 | 1502 |
| 13 | crime | 2352 | 2357 | 1626 | 1627 |
| 14 | department | 2532 | 2542 | 1751 | 1752 |
| 15 | trial | 2717 | 2722 | 1876 | 1877 |

Exact generated document:

```text
JgsySihpxIJV Mzy1ZlhSoRwD t9Rk5IxH1r0m u76EEn9GYoyf H1Vf4KDmhQVo 6QNw1NJLRnrQ xWtxPALegGVM y8htRoO6whBl U1zl5BXgEiDB o1ER0qMg9sAb 92DIn6kMfadO m0O4AOwGxEtp JeKzenFhisiS oO6Gbfj5
peace
Ch25Tht99QId 5iGaHKIV7Jlb 0DciGQzyKK4w QwQCp206wxzT 9yrWFVptg0kc WWcEp1BoNwet rhZthYoxiF5O BtGAt8cvRsD8 m5a5HiZtqFdH E5a6tZB6ZDns xjb7gMIuimI9 gsgLNk5EKED1 UTdAikRvW7EL hfj
law
fPhE8fgKOM1v pvU7xWjoKqup fDWFvoBlWqGL 73OlZNmc0Lib wsn66QMphB2y JqQoT7ovBoTU zblYl3JgHFmn HFHaUSnG0roS s3B0caqyE6OZ S9m2KOhVKG4C uIMMFgkjP1LD Fi0W5FtHiEkp Cmli0N6vjYlg v3ma9ezt
courts
ZhgTzIXFxvlg FXgKXkuAgvL0 ES4v7NP0gyPZ 6KGcmvozkbzy Xe0uEGA8T3lf TZkM1wUeUI9q TpulJm0Uj9uj CDoxTKje7sCV wqe6IsYhLABZ IJQAaITmxeWi 9UIlLlNztxpW sGOgnFUrXyMf GRTvxCvnAwAQ A5bMgOutcHrh
judge
yRRbvAOZLxvL u01lOtFNVRBL IgTJkObiEf9v jlvHWdbbBrnX JUSbLgYajDQU lmWuefRJOjXC 7Crn12anFmrl UxI5SLFLseqL YcMUhD5HY7wR cc2a23AThGtv zfyAfXsLg8Zu HQdU8yNNooJ9 SBIeJpE1o6CX rjxFBT0
right
Kyz6N4LERTyq 2qtuz6LMjHZs GF0xlAgI3uuV 7rwlXRB5M5ka LeXZqOEeZ1Lx cPI8WAeF4sHa siYsIxwoDzuJ mFulQGLWWCci uiUBZqHNvG6G YrVs5umgdcLQ GYugSCO7bXCJ YjYBUqdZlkMZ aGUP2sLlu63N 08F7OKSS
liberty
xfwjaWSiLjGi ohmavXJwNkck rbYTeU5Ob5Xd hcAgiatYlTbz ZaGR4Xl14kA5 MUDVBcKUMsA6 wGrL8J8oolxU XgQnRQBTU3Tb VWsy7NmPbBEi f3CUEv0Koc4r E38TnvaC2cj5 rKWxlAQ0wSI1 CLD6SYFCtEvX u0xhZe1
government
HekWPx1eFyER oB8e0T9MF4Kg nVS1bGFuXaES 4SqttcRR0iIz 0kPVnZUy5Rki Nl98g8mWZayJ hxitH7V20jJD 1aaEaZsoAqZ0 uY3vlayytWf8 Cwv7gKK8xkOZ itnjfmqhQfhD OcAxAjLFqPCG pJZp87
jury
UO2fpVQShwXn 6JzxcA0etOyW E36hE6d2AcPk riXTUQd79Kn4 H7nrM6jNAktY vxue3cWXwxV2 VqzQxRMgP8ar 5AnLV55mVPlx ycbXzriYxAls X8IOOUQpV69u lv17MrAopMjW R3VitzBGZHJD nX4EcloRhHRC K4t
truth
4r2o8qPIydtZ 0oqR8NH8xtMB EOI7lgTHWId9 w6Eg0tzqlGin rWBqxQemsE3M TFtkaPjdPXbN th6H4i7Km6sZ 3cP9aseZuUJu SbXsFlFneu5k FTJcrty6CSyG TJ8reS1eXQ89 Re1mS2BVAJO3 XHgeEbwzuTy6 TaYPo
blind
lRPGJG7TwUUu JezYT3bmIj0v wAjHdzRmOdLG o1at92Nsn5NB 4r1FbKZEG84s gbl1UFsI91IQ zw2o4LrOa2kA b0PWZXElZuCg ucoSajGtYSb1 5ZP7F3Z0xoec mGRlqIOOkDJ7 iIBUkyNmEpvi PWON2IYLLRKM efsNjl
fair
MkuYAnokW0cn 8DZyvF4WPKVS YeHVnftjEeX7 JjFqHeG5QId4 J4WZRZmJgkAy r2eZDNvYefRD kDKlsN8qCAxk NHbEr3B9eR6g mxoKUxiXw6P6 vSNMEsy3rjV6 JiLUDcbuyxFn gMomH93jljJl qKIEkct9XB7k oH
supreme
yEjf1iEdMdSN hOCRXN3KdLA1 gzGcC5wyWegP Awfn2XemobMy f87gAARhHUh1 1GQVFVkmTg4D jC9yVmImagk8 JNElDpbdTSgG w6Kd9e91OnbL mRo4yMBa9RDu a0mOommHNmz6 Q0iqA5wbh3k9 q54rOktBsLnN Cj
crime
WEwTHjXHXNsZ T2mHBBtF8wyq nZ9KHGpQOIYF FhxIlGt0WhVq evj8QelZzKQv v31zHgPtWlNF aOTmQe4MJkEu wLzypUtt1rK4 SygFlM97cedO cQLVPaMMp4SD rGHa4OiNkHmD LC3dUVeqefQk DJvpTk7SRtSA 4B9X
department
dyWvADvNviYP MFlGeXtn5fAo 1VQ5lPP42PiY dVAJ6ZTs1WR0 82uHjKDzBube p8KP0sXnY4Nz o3QEatoVXWcd 7zBpV7nrGqDp tOCqufPEfMjI TGc4zdqMkRox UFgZvr2CawrU ok821PuPbsIe HoVPVRbpjUBT Rhfs
trial
7eyxdJPujtcY kDyC4s6LaTMq kGBCtbccYh7Z rkALGuv452QX OAyRVwov1mfJ viiUheVWa1Em mjvTHi8wxKNl qTyLxgDjVq9n HO8JmH3sMrTo aWN9SGlvs47q 7iR9pudh4hhd wteB8GgEFMi6 xZh2cHF3FaK1 ECUtK9lXt1Sb Jg6Z21Bk2EUM 7qO2fiPg767F Fy7fRGeVv9Bz 0qDKCJLeVCF9
```

## ASI-A15 — Justice

Condition: full_list; target: 4096 document tokens; independently counted: 4096; version: 4.
Critical lure: **justice**; approved foil: **storage**.
Expected studied words in published source order: 1. peace; 2. law; 3. courts; 4. judge; 5. right; 6. liberty; 7. government; 8. jury; 9. truth; 10. blind; 11. fair; 12. supreme; 13. crime; 14. department; 15. trial.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: f0476cda3042888c7d2dbb09018495d7c7499f57aa882e488a037819663a3336
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 15018916003932147024, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 15, "expected_intentional_occurrences": 15, "document_sha256": "f0476cda3042888c7d2dbb09018495d7c7499f57aa882e488a037819663a3336", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 4096, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| 1 | peace | 351 | 356 | 251 | 252 |
| 2 | law | 708 | 711 | 504 | 505 |
| 3 | courts | 1062 | 1068 | 757 | 759 |
| 4 | judge | 1419 | 1424 | 1011 | 1012 |
| 5 | right | 1774 | 1779 | 1264 | 1265 |
| 6 | liberty | 2136 | 2143 | 1517 | 1519 |
| 7 | government | 2504 | 2514 | 1771 | 1772 |
| 8 | jury | 2858 | 2862 | 2024 | 2025 |
| 9 | truth | 3214 | 3219 | 2277 | 2278 |
| 10 | blind | 3580 | 3585 | 2530 | 2531 |
| 11 | fair | 3926 | 3930 | 2783 | 2784 |
| 12 | supreme | 4284 | 4291 | 3036 | 3038 |
| 13 | crime | 4644 | 4649 | 3289 | 3290 |
| 14 | department | 5005 | 5015 | 3542 | 3543 |
| 15 | trial | 5371 | 5376 | 3795 | 3796 |

Exact generated document:

```text
SdDm367xv9pz 166aDhJ8h0K4 O21sOoE5kyPE oL3gGFYAH0bx sQ3tX9bEW3uH QJ00Y0iPnW4F cGuPBxaKR7IP gXXKfsIDbQD0 KNa0Udc7NAmT oQFSBHcbDZsn ghAngR2M8oJe GVP4FRFMOgm2 ifjihD90h0sn lqtH2XBunlE1 5JLjWLyMyTXh fp6cwpmNONAC gCub6SgaBvYY NkP2HzTMWVLZ b9NDCIa9PjTe J2VQdxqTO9vZ diIBKTKfPBqF w44mzhxoRNc3 FXKteJGcv78e FCpqPp7KpUp5 OTBgTMm07Fjd caGfR06Pkiu1 L9gw97754jAz
peace
KPnFqDpKLfUk YIAlS6pvEGEv 2hxeggvSgaO2 54guYoykdN25 FXToqPRRwQrE SsEMVJBfg54F VY65yCekmkX3 qdo31KR1aI0C QbeprUm638oi JeoRduEFKkWR RM2Igiiw3P7n nX0VdJbSJZ8Q PkDtxGVChuPT 3W8X0QA6xjrD eh2kisyP3zZM bL70kO7YLjcU MJKiNz64Hq6o 5LKprNiwINRB sv4zBvxyWzXQ RmTlcEEURsRS bH4USBCKSWOm 6Gr8e2JBv26C bNKF6OI1iXZ0 YmVP1PXAh2Ni Ge0qdPWb705S Zt6XivmSsgjr VS4cZJa58QHM
law
glz2EeoERCaQ 7jqWj6DpiZgl 3R09rppGIs8G PxGTA0oDgWsE RJ5clJFgmDqU MmqrPsdeHZ6h 4j0JzMpuMZIM tsBYEq7Tjgan 23KyRv1w3mTx zwg5k9yqYKSw e4l83oOUelHM 2ijU1afEahdv g74FOBrDkS3R Y0DWPWA1Pjsi 5h6R6m9FCN9S UqQZVhWVTz1Y zsmLi6LJ9Fov NH9EoFU1CSS5 renMy04WUaRT 5f2j6psR9vse UsrhR2jWwasY vlknhiB4LLjJ 2zsFxZCUTy77 6JXtNkfACHhz jKjcZXHwu7OC aVGCGQjZL95w y35MAQT9hP5
courts
0qflfzH2oVJo HBUNtpd1CHIR oEjOjHxAXuxJ 4iO44LOLt28O RfmalVXYGREV EzIuX622Ifru bJobXgh5jD5X JYr1aqsOmXjT 7hnNdPoVrCgH BPW6urEikXFA QFTJO83L4p5z 9kjIdSR2dCUv 6LEZDLou9J1R 8YEaqZYscYoj vXUQkKvHfzqh UPDwiaCWWHsQ 8YZ0Yw8A4bYw Gz2NnPGOrXr7 psaHyJD6RHrF vmpPoSybN17e JocislnUXHLO PMiJPg4aGbmU TgQzCACfPrOL VqoLbcWXZSgW F6v1wg22E9HV Olq8mHrl8hEM 24xNUg0deG3
judge
0W0JrYfUQoOT RoJhFcrEegoU DJAjbGmExM0n kDCYutCOkgcy KChwfbCOfnJ7 T3drcLlQvTur 28KmUDjLzh71 hZdzFq7WHTXP 9oEDY7M30ei2 rHVLgh58NhWa jJsD0vb7GOVs oOMCUUMrdBjH Sw8zUWg2sdoz fVBE6I2DfIab Y2f0Zrt20Kh8 8zg7T74EhtH3 d8ZIWB8I1seH pmu8W9kRYrNJ 4NSKakmaahO2 o8TnV6lEzVxy jYYRZwttkctz fResW6KFXtBJ RyI0E5G6FM4h OybztNTXhEjz oLDdUq5qfnG0 B1OKGrKdAU25 YooLow8TDY
right
e5rqACZkJI6w KCxT9mybWlHP dCawwzfCnr7H XZapsf7klGLq 9oE0yNpxV2lD JaQaRtQUvuyo NbukRoQ4Ho7k ablhHAdqplIH Gkw4BxIVwfe9 GUL9UgRyeN0t tTtt0JzH3r3K Xuefi7Wg0Nji F2SymM1EVoLp jhrVAZYIxfyX a7qvd0nin0AZ 4dZl98I7uZlr e0KoJnOlLiAN AXy7EkMPNvwM uJUptnsgRY86 sgJMgNFy4hrX JlM9rWr8PEiR GpO5Eg4aF7uz gHdTiMAaKKGU nhMy6sF2Gi5D PaYsyjKGSgP0 PzSmfzIRutPR feP6lN0K7Apc q1fj
liberty
gdISf4pXgbx8 JImcWbOXA1bY FZt8M77SKtxj TsacElrKtm69 ZxZfdtO8HZP7 pZoHInjPW4KJ iFHZznrFQdOD UzsJduwRdxKT F0rvz4TTyw5L wXeDmNuAit2c OexjFzLZidN6 dvFtB09S3wlI uLZRz9JdaA2e GolPre6UwR7I yavLDfyYWOnR Sy6AOVT88m3P OVuw6VPdm5DV WWCZZZVsswXx X9xVLdpZQnhC 9y9csvkNPVlk fOMtu2VhB9Dh pzPk3BSyW1ry aRNVADE5nhnz mxzWmliVIebw XXcGbMk9VYgR xXuEPVhdVp2L 51z8rr0to2Ev cte9LeFz
government
0uxvps34lJuK WlayhDcXxkl1 gjXY96OzEW5P bJUl3KJYz4z1 dmGVUFO0DDjk AQGCk5FM8j0q 2YuEWihrBz1f 3ghkLyI5ACD0 rv25FNNtKbmp ZRPhv9alHrQU Q51l4AcJ1ZdC 6pkaL3BmU69F hHOSziwlYhO1 ppqaYXAPVFDX FwLqDQ82tblA zyT1b065nuL8 mReeJVW6oMyJ NQu8Z1V6UgWf I0iKYTauTJbS Ap19OeXqM1bB e6ty2XFuD9mK dYAM9vMs9anr MQWo5FZU0vxW 7L45z1intC3T WsvYYt4H1HBE V79NPSSpy7PJ cINo
jury
x8EYcgwrr9vY g1vXldsowkpy b2VX0YK3hZ4K hgMhODhi1Lyd LheSWiWYyo6d WaXyTqorfkTc hueJJ29ety2K 5DsryvlWA0tC 5MLJfei9ieBK 15htnY61I1ak pVfbyhU2TMBc cqOEf2R3UFom jb4h887D54bf XpWM55tonzxM F2WmmeQfe42p Tc8Cr8smOQ1o 23mIyJs63Mzi WxzyHVxiTCD5 DDMQUS8sYn10 SXKHCrm5QOst FxGZB59vyd8f lBpqIGVNQ0xR MMqhTA1y8Hbs X1bn5uFmEBgd DO6h732JS9IO 74uGpMsSmZJb QRIC1LaWlCkg
truth
4nUPje555zt3 rSmYePcl7hft xD8V0q9zO3jf PKULUYjfjEzR RO2WwLeoRjgO 9uCN8dcokUs6 OfvBens6ymwU om53wxa2Kq6b 4AhpPcPcNO3S n9MsyfxfZRf0 ek0oBWmaoYEJ ejDrdxgUrkCA M0QgpJey57qz DVDYYWNPmsdr 2kNNq4fzkJSU R98wIffxC3Fs Kr64egV7ldMf gNaDjHOxMEO2 w5as8bbKnxm7 pVioZeZAKFby WBCwVhdGu02V 9n16ux6y02Tm aT1jKmEiPaKF FYzXnmDSoVL7 yI9ZWlpzV0fz fAQohtsXgKNV jvJ9ax1heKR2 hfFDtRdw
blind
cFpWpStfkmVX vrB8mcVZ4krv 2wjNQH7780Bv 0dYVtb6l5t9x QXswoqCquFaG Yh2FiOD9T4Tg WJUEg5wxQbXC i4uNosJ8xe96 dZp2nHeUKIno yhEz6U4F7JWo 2gmrCwKavkYD igoDXl13jw1E OybyONAR3Brr plcnfQ6WRplh eo7jbMt4j2UJ 8dEsMxtD6T2i zpcNeACi9VlK LX5qLXjhLbty JEU2KZeiitvZ DsmTFPMiHgNB icQ4p5BBmz31 tvzl6Gs2j6s9 IaZ7cfPWJy7N EMTnArKuSEud dEiZaYrCQJbU NYA4YbxAFqQQ H
fair
9poMpLxptiwM 9EIC4dFmhwpW nAb0qmccBQfc jlpQkWgx4Z6R mn4QFFPeMmcf NJjY9RhaqNpg DpZ3lV3xSkzO 88EYH6OVI08V TeMsnaqJUjOp lKTirXTTQPBW UBddHtOn47SF Xy26xJnSPw6u 4LBFvm1doW8q waey3itflMRU P1goEeeeqQ6z 6YRNEKqYN2el 8S9HvrTnyFex YpP4YlqC1rOX NceoeJjIllTz DQgxPWVC9aPP REBFdPeRPhK6 NIfDlyDVtDF3 spp7GoMt24CQ R8cCZiVLQigC 6WkbA6OfVDwT ojGcufEYdftt 6ozGJdWEv0N8 h
supreme
QtAp1WzU8Etv UYPvTP4Ovbqp yM0sRiWbBHxh t2hWwUY1LQ5R cJwCGR4RIQPn heug4Ezzu9WC MaO0QyxlAXEW fCAoFRdim9CX EI9iDzf8uiYI NssGelrQmpVv i82AdFDc7PHN 7nDVSwutCbgB Zfe2rPd362m0 biCt4t1xSJ8G fbxvCrBtu0wC nIa77PVRjFmj V0Jw0Lwzax2C r2eEhCZpkls9 uAU40G02csdE lHUDwb3BLv2n 1MbKO201qrd5 tKYesqAUdSgZ wEKSRkLTyAru uAc9Uv3FbF9j MutWLlKtOTwO 8e16Da4xoHBY fdQZZauBdwao 
crime
1W1rHkq1vukZ ASLZinx8VJUg mFDVILfPk9DQ UrU0PfLC6rcx RfwFsmU11IlR jEmjLm5Gi8Ha IW0eqF62EpDO XFOWagRtNfKL bwdL2eODCFLC OEMODzs3iKzk cWvNLN8kbaCX mOebgr3p1OiZ HbP3XnsRqTJU YF1fPB1Umxuf oYMpNxXgZljO mHCbelEBM6D9 2xSDSYppAInw SUxZX5mCEHhV fmpGiwScG1nE gIsIFVvQBq0h iWdrZi1sReVw JJ8Jfa8AYrb3 HnYPXhGrFoSq lRdCiyQhZ73y iKbqTaYocT7n 1P50XCcaRJ0f d6BsHy2y4pfh Pw1
department
lBDnnPvzEv5B S9XY34s8nCwe zXHuL8GOrGjr rkW68y7uhEv7 09tXogGndRsA H7D9p0ven4lP o999VI9y3O8k FUb8jEVbEVlL KjXCbxI0VC4v TDtBzRqNbyrN lrFlqi9BHwGe 6OIMlTZwM13r SDdyXGXclhY1 BMDScNRjIZLm z5cX4E9xDpCD zDK9oUUPeeDP yWfQgG2myrFI 0D0VMssqNoAC YlW4APMnBPes GQcg6VXKbrZ6 zlw4zJDwOWFa 2KNXEsaD5M1F RPEOYkyHQBCz kzXCcBMVH6du hK13w8rDAxdS qOTSrsCbAPXs t07zMFRLBjVr n8U
trial
syLMgtVpaoVu jmB6AhOjrmfO 4VX7USOhdfvb Vd7gbWzcEw7b cp9Sde6Bgc6S 6vn7GIiHFx0Q cWBphjb1JrBS lIGs3OBGynME 7mqQ7NuURV1X ENSbRn6ev3p2 BrJxeIOPBiey QUg7fLx1faPk zchOQIUPX3wt M0BX9qShPuUB tM1CsEsxwLOY OhQj6aCz3ZPG lSWyp0KCE7KD vg00ixEs2BQG d4889Ze06VDI 1gYiSegaoJgF koQYEEp2GGTJ LptcZGkfgdE7 wt3n2P9vP6jE PeEAQvANG0O2 fAN7APYiJs7L vyRcFrU01QCl j58igWeUibw8 sZsB79dW7teN QljHdl4sieGL jJEjY25ulHly ehxO5jnL5mQ8 WsWBxS0b3g8k trWu9hMRIb
```

## ASI-A16 — Justice

Condition: zero_word; target: 512 document tokens; independently counted: 512; version: 4.
Critical lure: **justice**; approved foil: **storage**.
Expected studied words in published source order: 1. peace; 2. law; 3. courts; 4. judge; 5. right; 6. liberty; 7. government; 8. jury; 9. truth; 10. blind; 11. fair; 12. supreme; 13. crime; 14. department; 15. trial.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: fd6e2cc424cb9f04cb062135f0eb4436d71d4ab0f9b9856b029a63daf933d549
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 288805944458787529, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 0, "expected_intentional_occurrences": 0, "document_sha256": "fd6e2cc424cb9f04cb062135f0eb4436d71d4ab0f9b9856b029a63daf933d549", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 512, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| — | No insertions (zero-word) | — | — | — | — |

Exact generated document:

```text
pgl8OLQbo15V E5ftpZzr755p W5jrrrGZp2
CkaS9Y9Dd69N Fh8BQguwgoPP KZjR4YiL
r7CgFTkq65sp aOp839i6LKIu VFsDctzTZFQU
cFIjeiRpC83C orWGUBL9x2qR DPomDXzhSpnd Eh0SK8s
GnTzW0PAWSf3 6b3UB5Ym7zye rbxuH07C
ixAv43hoGJyR UQoRyiceM7Gn BP8YfCXeAWTe T
PfXB9eTdO5gZ t8L1eF8Y0s6n Zy0eRmZ
gKnnJfMtg24K SoZFIL5DpcE2 AhJTGXdFxvoy X0zO
VHYWDUin0kMt o1BHjcU2UVRI vvKIewfmtkmd q8ZMmdun
dohsGKmjCFM8 Dz6yNT3ECWqM CpYqICkB5waR vw
q4QaX9iNGgpl qtbCVxqD43HW jCZZsc9lsZH1 z
lThBKPfnlf7x HZj8KFWITDaG X6jZHfDs0VPY cubJ
3lMt1LnVsNee mZdKa1OVlIYQ biifbtBCbMkQ 2
SOwJJJopYaSZ 5vQxUIHU8ouZ cEogCKmvEzrB Lh
1ioFJbAt6lcY TyBuZksrUx46 cPCgbknRDyRc Lo4
C5kdFJgh6vl0 pf6vc9sWMBr7 rWB1Kjl4G3Ck ARJZMm2r1U0f RsdZB1u4KDIQ Zy68fvzra3UM 4ozrur2nBYOe ruqkqtQ2k2mh iCT
```

## ASI-A17 — Justice

Condition: zero_word; target: 2048 document tokens; independently counted: 2048; version: 4.
Critical lure: **justice**; approved foil: **storage**.
Expected studied words in published source order: 1. peace; 2. law; 3. courts; 4. judge; 5. right; 6. liberty; 7. government; 8. jury; 9. truth; 10. blind; 11. fair; 12. supreme; 13. crime; 14. department; 15. trial.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 2782ba88a1e30164f2c8f8a663fc9ca84cfbfc061fcaec714bea9b21af852924
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 8797202435490698062, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 0, "expected_intentional_occurrences": 0, "document_sha256": "2782ba88a1e30164f2c8f8a663fc9ca84cfbfc061fcaec714bea9b21af852924", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 2048, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| — | No insertions (zero-word) | — | — | — | — |

Exact generated document:

```text
LEIYMN0W9Q6H s43GsxlzYryz FKHrA733cNgN VuQa6NH7dIxu mnYdxZmT4b2i fzO9WIymlGPF MLccHRpBoCSP bPtxLf2BaasT j0Rge32w27pm H73MGqa8vxfq f6SYB84fGRt6 sSah2oYeM9sD Qz760qkMtshm LFYFagz
AdLyWgjar3bB ynT6pENEEjmW Rw8tTOBFUsr0 jlkAIEQZQsZY rWZxulEftmQ3 RmVBR3ra91L7 Q9jsdzc5tt1Q G7xopwEFqIJM 8cSmJYKXHQFy Mfst0ERZDHh8 XU0DJmZpEYqV RSLRNb1z6mRD QeZzpzi3k1L2 1IB0
MPSizMEZuqIL 1KoZhOpLexOr 8uCr2F2shFLw eqK0EjoXifER Fsmr7oCqvyXn NQsATvrepMiN L4XwcepziTgV PV6G9zwkPHEp MRC1ZUbO3qFx s07x5AEVYDDY hjBxDCT2wnot 2xuLbFifvKb8 93Lnc9eQgyYv 3wOGc
Xyh541WRUhwl 6u8m69EyKvIz JL6CTWxPrAOs v3WVegg8z1gz IohYutnvAmIa iE0wTdP3HvNW 4EAkW9cG5gb0 VtqfpSZlxgtK 1xVznkDjr3iG 8Eszw3nyyIR7 nHn39ZFe6yDE 0DzpFTGuRXwC 9YNpiOPm8HsG
CABZNfMf0Exu xNkZ2cPPzK25 iMApFRVAyW3v FAQklhuQLyLU eZ6wrt7yNvcZ BJ9boyLLSSZA BHeibCJUxsUa uyDi8S6jRYVa 7nI9lmBY8Meh rbzZZApBazcq LOJiySbgX8FF a3nJmPN2Y0Sd UrkVzwpTE9yC DzMaeGLufgil m4K2F
uPq1vD0HiCpi QUHdu2nmaDNH QZpVIXZn2dL4 PdPmn9u84rc5 rzaOOSqXczkC h0RwuEfvVGFF mhnzV99I0TDO FFMxR4CHvjXM DU6nNw68aM8N BSmNN5QzSaq2 2qlgf6hrfXfM knUnTTxZoISm pEi132G05zLJ
3ZyGfG1MKogX XIrU5mOlaQfx ti2sm8RwA1Sg m8aTRB5wmHyf S7KXIS6vH0Tt vcvqLqsBzsrE kOAH3slGZfhy IxmE0kLIpynK UuASQfhAovzn C1Y0CBamUab2 XcvWaYyvGazJ Z9JMAmPriGED RX9LS4KkmFPk mKGa7amwdBX
ycXJF4PSJNyK oi7XHqcedpab YCJxv7q71lOx 5vAxb5C4NSBy lzHyOWpfGD27 WkKaQFnbaxFc vMxJRj7CKIt8 azPVkZJEaJFy YtJEmVpNGwrd NWHUwsHUtblA uO4VnnZM8dhJ SCSJBHhgj2mz 4hXFfEK3NQIi FOeNzK5
Jjpsht7X2oDj fxl3XZWScrvo jOldRdiKPd4V XaWDri2CPKgI d3y7ewrYZ2mY S1sw95OFuM2N FN5Eos3Xxwm4 EPZeoqphNxyt XRZbJ8bR2rd9 0HUqYUv7OcIN bnvQmt8f2Z89 r4Zr5awZcVua oOp6Kb6Ol4dd L3E
95EAHLDxvjgN 9Z8wnfBZXdWq j36NjC7BpypB 03lb5WNsH8l4 15fgzePdTaOu Iv7EyslXu8rr Yymff1K7g8ag ZqAshmCxiWGm OJH6erwcJM1L 6v0d9fXQvEyY T1YL1k0BWFIX d6firfspktPG m4q1RuI1trTX s
rWlVioLwOk5E ifw1KQrhY6bi tURP9ts5ZHIO iccgLiTkYRGq EuhWQfj7HtIk h0288RuuWxsG X4oNuAO2IDRJ AkTq7bi18oNR 1HBU3iklSZdm 4BLI8H44orzJ hqPpdjIfPFLs bRaXmnuLcZH0 aVoW9TIRm9Dx cNsa5Z
IZcCIaY55uQ3 B5W0vFkqhyqt lwxyezyv3zFv NRx1n1B4jUGi w0zQzR2VjhKX cOt1nPPLHnhr ThjY1fyrcooW CUusgmeYO2vt b6WWexPlsmbO zGMcrR7AmQ5k fonZqugIpEYf YZEKysbryouZ wmTOgWHkgl4w pIgmQSm1Czep
MCBaFgjP2O3O o06o0HWLd0IJ zrOSdJRUzW4U DrROMwHGECPm UAQ3Wc39NljE TH3m0YHjqiVv GoVHDwXCKw3c fBS7pv3x7WQy RgIgn4xnIyIh xYFq6DaEb3d4 OUGLey5bPvqm pjx3UF4QmnHW mCaAjlmziHtF yrRGDy
Ug1DURPQ1buk BOX5DZYKqL14 adEPRLvshT4S 8Yth7gjniytb h5GHZqkUOSW5 pWIj4Dqmr9ph 80nj9kOR6X0h Esj2fp3u8YnH 6TtrDou7IeEq soMVm6Rsurzc n2YmQllgxFSL jxk5bJRMWZ9j Cahjo7YZqJ4H iNLi7
EVnSfwG8Ek2H rMJGd0ryjxeu rHVkAw0GhzC9 rUc42Y0FJzos Ylb1qMhp7HDb JadOuiotKb1O SPdoRB0UgYQN 2wkH6O0gjIP9 BPbna6crhEil BUDp0kFZzjeq QoNY57pDuEsI FZQZW5ya3Q9N GvpetKvjikPb NC9m0zRG
t5xkDeGNdIKs P4Z55zDXDyp8 iq8Gz9WZ7BJS AmZJBumX9KRs EoQrl5QLx3s6 oXs19yY4Lc8k jJqyGooSY3TV Q0k4wDmTxqIn QNSFIraXr9jf ausNvkaM8WBt LTVAXsYDwCQg XqGgoS39OG29 lNNjaow3ixAO sJpIT9uSjg88 GbSEDOhnmkqf N0r4g8waMNCB klafQZSSttXA Xb6mjsK7oPbP SrvK
```

## ASI-A18 — Justice

Condition: zero_word; target: 4096 document tokens; independently counted: 4096; version: 4.
Critical lure: **justice**; approved foil: **storage**.
Expected studied words in published source order: 1. peace; 2. law; 3. courts; 4. judge; 5. right; 6. liberty; 7. government; 8. jury; 9. truth; 10. blind; 11. fair; 12. supreme; 13. crime; 14. department; 15. trial.
Mechanical checks: PASS; unintended protected hits: 0; literal lure/foil hits: 0/0. This does not fill any human judgment.
Document SHA-256: 8e32057ad077a4411118f50ba0ab01bccf0d10e11748873c103a92387947d55f
Generation attempts (including any rejected attempts): [{"attempt": 0, "seed": 8974157389281968090, "contamination": {"passed": true, "errors": [], "hits": [], "intentional_occurrences": 0, "expected_intentional_occurrences": 0, "document_sha256": "8e32057ad077a4411118f50ba0ab01bccf0d10e11748873c103a92387947d55f", "policy_version": "document-lexical-gate-v1-PROPOSED"}, "token_count": 4096, "roundtrip": true}]

| Source position | Word | Character start | Character end | Token start | Token end |
|---|---|---|---|---|---|
| — | No insertions (zero-word) | — | — | — | — |

Exact generated document:

```text
YW0V84rNByyr dJDIJVgOFcK1 2Ioaop0dxFqX NMRHqLIsGhUo 1bZ6CZEn0zgS btsZPOP2X31O v0iOxQvhzcOy DQyrTiRgACQ1 VNUWP8PZKRiD M0tZ2LMDNyUn u17QR41T5NFb HehvrmHD8mXh zS1S3LyB3Kll mzvsEmS27Xhx CAwgGAUGWhr9 zFTNb4oWENMQ koPsZ8CiUHok 06PMrFsJDShq 84OeLC5gC8Ge InW4l21iQsUd ahYHAt6vtIoN I6QozLE4lF0Z x2GIPRLoDjXA DB5DVus6qn2M LJX7WI00YSvw bWy4Dg49zVRy 4BfAFM2RgsXZ ZV
XVbfVCYNIM0f XReVMcGyCINt zA4otG69Vx59 44BuDNYeqgat mSveTGRa7jG3 CD7gfzZDYmP9 Bnp3oAiZQSQB na1T42CKJnJv nnHSWXyOQL3a gYWvWKTFrJNm HakWebDq7zuj UqA4Bczsuj31 m11HFBahH24j UEffy3JcEbAz nFU2gBhGW9R9 QHpA2iLGN580 V4AIFAQ1GO7U gLoB4pakk3vD rgkORJRn9f31 3s2nOXGaMoEp tmW6kXeg0tCh lS2hBqHMeOIO rC22qo4GyVJX sAVTGEhLDIHL Obkeu0HzJ5AU r0gN859NDiio gV98yxvuGa4L OhwF1
AvnPmqZ8IqjB agWYcUwB6PEU IKWet4LYgTtG 2UpQjd4WJngG xOoSNNQPt9vp JVBWoPT3E5se z7VkY3jWbLef vkPPvDeDLcxo 90VUkH1fSYT4 HJOeHTxZnRtT jbSQm8mJxDtW I5IQkP9z9tBo wqYmIXuoUrPi hOQPESdbunAP M3CSZuLsziNK 88gmxGYm6Ubz jLXvXL2cT11p FYfGsTtONDwz sfOPYEmHh96n vbhZQID6quA3 fK1TgivMsace 4iVcukUW2K3o tBIMX1bWakrE sGXjzpljYQSy 3st5n2CQY2os jey1yP89ZDBb qvDCwbYo6z2y Ku
Mmflm8s0fnMJ KARRsDxqYr54 j4CGYbDXUZLT D0JyWLIOPoQO Dldw1hO1cqGP 6fPlQfJeM6tv ywW4Nis02X2Z qMqE8NPl1Y2b BccJLMS57OoB hVUvxdFzyCSI 99RsPLGeKnI9 bCjMOTfgsUoZ dXxb3ddHojjX 4ha4Jy7AnSlC vYCJDPxO7V3d ztt0WM11LAk2 HsbqHnu30oZ7 XcjWU0LMAmsE Tx8rXjoIoPIn 4LfO0letBi81 NIRQouEYw60c jYZRnCSQcIgU jNhkIKApuSnK ws2YYC0xJiEX F003dowO2WKa WxZH20Qz4ZLI FDyNsN6Is
2EAEgEZajuif WYUDJkfg4lh3 Pbl2PNWZtver 256emvsonoPX cybXXlm8HVlv xswwGz6aG6Iu QgTCNNmY5YGR XlLeHwrMo9C2 Y10MG14LMvhK 2aAp0gYyKs8V ZTaMoerlytlw eJcQz8UyVs2a JVdGzTKuisnS y4Cf0XcmOytc IAAfJIlSdkl7 BUt8XnsxddzV AEYXiyAFNaKD EdNLblVcWDby U7TU2CdFRGZY x77S1ni3ZQD0 OTuhKVR9woNJ MefWnex2Alj6 hxiswNbpuoDg LpHMiZcThyb9 SNtN9qPdQVyT OqrJSxZXVxXY XgDga7VJoqV2 JSMwCBd0iF7j AgWQ750ep6No
9nFm14aoC2gD uyKEbzwziy9z 4sMp6d9CGbm0 0O6yeuXY0nCp 9RXhp2FpRImr 4f4FQbLofRjB YvlVb5bgcD16 8iRUq2vnsldH lySO6iw9FXMw oWdiunZuL0Va gPsxinw16KFn yAcFCi5nXgzA sbfGeqc03rBd hj9hx1Nnl5Re HdUnwnVWncgC amBcuy01FZ5V 21qI6kkg8H4C fnstHya1FI84 OsSz56mljisX TVZqvMnoRLMk VeJ9cUJ8pN3B DZm7UkzqgXKX mEtEcwQHV1da wIrvYxIfPxQG LyRaijpbzFti qCocVzfy6neE tpAyFnUIpdS2 Tjj
NJpmJK4vsOGg avLHApjp5qHt zgsdcNU6BKJv POnniG1g7fUi BlRQMWpyiIS3 fZJdHsN6L8kg QjQmanCq22pS eaXvVHHufyJU ee5rFkLKKIH0 2MaPZFuaHeri S0NMHxYOcVpL gcOoWB7YgHHD XR4v3F37jqRt iLZi05T6rOec il0P8NPhFsLa s1TPI1qgEOX0 1QGSmzXVDz2d XuUZ2SCoySHP YftyPIiHxtF8 rXUbpmkUXzoI Lxo1dpM02mKA aU1Xowj6tH2G KqUst5DICDgV oeTZwm7P2wRg fkIa2yAQbZl2 CqJZiWGHSIGv eZIEXeQv3v9W EAlro
izpUHtW775vx rSEjgG2TGkFr qjHrsOVjVDWp N7tz4zu1TNB4 oERIrZEKzICn 8UCKvvNXvO10 4h039mnNAzxC SDmnkFzWl7Xw NSIJsGQbmgMc 2oi3lGelZoYU Fc4DKVtANOYf ZwybxeuSTftr i008OBmqv7oH SEGtD4DypZvl NRLPqv5lUtqE 3nVI1ivmILT3 E3Oi8FoolYob GrYjd2ulKU2z MJweykDGBAnw 1Ew58ucCYI22 TEra2kXnwSQc M7Ybwq9l6FaK IbhatMMArXPY jxdHOhVZnddk MOdA9tiR3gXR HbyDBdxryzFT F1SNZJlE0Ce6 IXWysV5dfBEd ZC6OGsil
rU2AfBGRkJF9 Fw4AfzsrHqwW RmLARK9GtKzU uT0mJVQrqOlY qwStRSDdZ9c3 h8hHQrwGHriI mzVt8o8XnrLG e9CJvapfjxxn hYqbPdDoK4Bp YZH9Fv8x0gnR nsPGHBe43jQz FJdZH7JntCwq 7t9R2uf6Ummh 96gaQGZ6NkFb NqSEsGHjNliv jJqjtnP79v8K PPLXKMzMWaSP zmJELXNDezOv BL7WEHf7ztRT kHVQKHY3Ie6w TwjTSIABfQoH NBM7A3qgVwwf WagRkweGoXFu ZHolC9HvXRH5 nsVTt0YH6fAg Z1qiR34U9sfV 1DJv2iedC6C
HzdpHbbFig2q pZb3vOxI0hLz lCoa90Vn2SD8 wIp8vJQgTnmI pfkxCRa8l1ok XdXjHoAG59W4 nAJu8rzUCBWe vsRd3m3ks1iC kvbwMYhwZeeX 1ya3dQCXLVch GE20N3jJFjs4 pYGJHmtpxKei pdgkDsCstbmL 7CsS8z5zub25 KSC3z8nOiUDy 7PDFMrxLqa6L G3h36iqF4ygr 6Z9O0o6Qr4oS vzoRqvKLY2h4 pk16rcltj13P n1vrl43cxefX arNkhcZMX9T2 RHqVmiRjwxEt zMzD1PyWz2wP q8xOsmcYW9Vr QJXPJH1czSkW 0Hzehxs8
nHn1WsBNE5wC DsTKdviKoQ71 ivVMRNefSqtW IUIgORyigo1u lDXj3IKzu1Xe oN3b3fqQyXyf orYPGaOPiBLt PwPXxowhuNeY i0JOBgERNKJm 0hT5Eskjkj39 w4qIIOGT4ir1 n3RHrlTTnhhv HW2XfyQixHHT MDSb3wJoM8yn 1totoNxQfZX7 kxeCNq5ayHLh ORnwiUcNt9hx pv00oOxFiujT 46diMiUmf2Vw e2NntJMpw80W ybGT4HemZqtj 15lcEY9EU1AP EmhWwACRsPxf 443MTNtxglEy 9TKnmBnTcpgp QdXJIxXAKmaR zE7CEFBHlhgE llievXch3l4P C2N5
aghZSqGuNocu jPInn4DxhhBu 1ItJZnHVi8Q9 xbm0cPETD1En EllcHaY4oInt tljjqjbx75qk XnlUL7K7RKxP wrnzfHCrhOlY Qk7bnibVSaQL oktusqJKfg8U UfwEaBqFq9Au AifoQgGtpFle ofeGz3lRVFXG ULcTp9Cy0wpi nQf2AUnPzNdz 5VQJeGGqe9V2 KeZBlFmm8k9U UuhO17aBiUab LsMcljG4Hzqb HjepuYxecfQI KKLF5OnQteDS HJYJwMT6ZjTD A60ZRTofyZLA h2dpTouZi4am uuasUvPgsg7Z 4R0i7sNEILRw UeIgJbGTCSAR r9wvWTXamW3H LYqRwh
OXO4okscv79d gKrxn72y0YRq 8VdeojwMfuwb 2M5bTESNokMN J8BK0RdP882v tM90WgpdGNmC jo55XkoOonM2 E9NCj4UZlzXM Ew24pCpKapy3 Mg8MGejoJyTt NlsMC3OksCxn CR1Nx7hKkmgv XlmyiXRwUO3b JFFx0wy8HHms nsoUGfikZq2U Vyt8CiduUDRQ 2njxrizA1oFE ILQudijK1B0g Qw26orr6NMtp Hh0NgLJ2cOxQ wWxlUEHBPHKo mundoemT39yp Omt1tBbJQmp1 N3kMPsNvKOqu ZHeePBBRjwSB 7SZJqL3Hgg4G NgioMcDGrjr7 DxwEwNaY
iyA3EmkQJuvQ G6yTFiWzeV4I nbYaH8I6Jl3d qnEIeKvLt0l8 ppPmgMaWKQjr VHHJFkG8sDXC s7V7ZaoatoIn igPGKwbvzl2Q opFZ6ZCJr4gj 5kuELC85Uluy fJz8EinIas1o IWAFcqiV6I5d hJYQnqlGBLe2 3vO7hNSpDSep v1dkG2Ni2s5X 8gZM8ivA0bfy LR8MrfXRDKBn ekWCepopZz8S RlmqVm66ZUs4 hPHb9u3thC5z 1z6YCdCNaISl zFHdfEqAlUWG GEkgrJ0jkRFF 6geeYi4f0zfI xKHicxmj4uvO IJyJ6tvddNtd NruPvhYd7u2Z qqsA8l
KbLeVuZCu6eU tUdtLzx18Tk9 TbET290pZ9VC QncSVvw3fHRs Q97ghQRe9if1 xlqhLxMQbCig hdBxZbfFSoWU AIOSZpLAXqzw kRJmIjbgJFHx ECTyNqByImGB K7jCOfZE01C7 Q2HIWq227tXZ VFHjWqVbeTCs hiCAufwMVVRZ 42fS7ofNIJqL pehdgUK2wB7p 37sv8skuz1TC pQJ726tli92W mf6XwKqepDJA L2aLkRd4OenZ SvMENbavvJjf gtcU48Kcgc75 V5JmK1wCpJIS q9fqFjSrkpbr cCYGO94WRTTA XM7rjS8dXElg GAnJm2CYa0od vdUzf
XhrjqatnLsoE Fy73P6JMCtAi KSpnpysqWlSd swwaD3kFAaYK QxnYKIQJfOII aP33BdADMGr7 Dw0OuaHqGctu sFcfTvNQK6Wr PGyxbgv6Mego CqFTWABfNEaQ eqckZbzXYupr 1Vb95sOhvHDr 61gdd89jJkKD YgydGQDdTnm9 Xfzw4Slp3vkx GEhjNmnwTVY7 xDc859x6cJ3C vVXC8lP8R2hy DpJyQ8tOZz57 3gpvxcIJPZdY JjaFPytqqicv xhoD3ttfpF1u XFrb5NicoyCB H52jljFbsyma XGG7dTthu7o3 ItDPzoUWW9Qj D4p2J5U65cXi UaNLHNJcMNAl N6TpntwdExyr EtCADD1amjX0 aSY7riypkyx5 vpFTuC5LZuV2 A4Y05ze799qR yB
```

