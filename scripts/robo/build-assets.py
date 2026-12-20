"""採用画像を基準にした共通SVG形状から、全バリエーションを生成する。画像の画素は編集しない。"""
from pathlib import Path
import base64
import json

ROOT = Path(__file__).resolve().parents[1]
# WorkHub内では公開素材の原本へ、共通素材ZIP内では従来のassetsへ出力する。
# 同じ生成ツールを両構成で使用し、素材原本を別フォルダーへ二重管理しない。
if not (ROOT / 'assets/manifest.json').is_file():
    ROOT = ROOT.parent / 'src/main/webapp/kakuichi-robo'
PHOTO = base64.b64encode((ROOT / 'assets/reference/adopted-character.png').read_bytes()).decode()
LOGO_CLIP = 'M260 100 Q330 42 445 42 Q545 42 615 110 L615 310 L260 310Z'
EXPRESSIONS = {'normal':'通常', 'smile':'笑顔', 'happy':'大喜び', 'thinking':'考え中',
               'worried':'困っている', 'surprised':'驚いている', 'sorry':'申し訳なさそう', 'wink':'ウインク'}
POSES = {'normal':'通常', 'wave':'手を振る', 'bow':'お辞儀', 'point':'指差し案内', 'explain':'説明',
         'think':'考える', 'cheer':'ガッツポーズ', 'sit':'座る', 'inspect':'作業・点検', 'clap':'拍手'}
VIEWS = {'front':'正面', 'three-quarter':'斜め向き（暫定）', 'side':'側面（暫定）', 'back':'背面（暫定）'}

def path(d, fill='url(#shell)', stroke='#081d2c', width=14, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'

def group(content, **attrs):
    return '<g ' + ' '.join(f'{k.replace("_", "-")}="{v}"' for k,v in attrs.items()) + '>' + content + '</g>'

DEFS = '''<defs>
 <linearGradient id="shell" x1="0" y1="0" x2=".75" y2="1"><stop stop-color="#fff"/><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#d9f0f6"/></linearGradient>
 <linearGradient id="blue" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#00caff"/><stop offset=".45" stop-color="#009cf1"/><stop offset="1" stop-color="#0065c7"/></linearGradient>
 <linearGradient id="screen" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#204c60"/><stop offset="1" stop-color="#153342"/></linearGradient>
 <clipPath id="logo-crop"><path d="LOGO_CLIP"/></clipPath>
</defs>'''
DEFS = DEFS.replace('LOGO_CLIP', LOGO_CLIP)

# 頭部の輪郭・耳・フェイスは採用画像上の位置関係を共通座標で保持する。
SHELL = path('M89 362 C75 204 164 78 314 40 C477 -3 633 45 712 160 C781 260 799 424 714 507 C601 609 352 644 191 574 C124 545 94 466 89 362Z')
SHELL += path('M197 559 C347 616 567 581 684 522', 'none', '#b5dfeb', 10)
EAR_BACK = path('M734 211 C782 217 819 263 817 315 C817 356 803 383 780 402 L753 390Z', 'url(#blue)')
EAR_LEFT = path('M83 361 C46 370 24 407 32 452 C40 508 83 554 137 565 C158 567 176 563 180 546 C188 508 169 436 141 394 C124 370 103 357 83 361Z', 'url(#blue)')
EAR_LEFT += path('M55 410 C56 448 79 503 112 520 C136 532 147 514 143 481 C137 446 115 402 90 391', 'none', '#00b9fc', 11)
EAR_LEFT += path('M69 401 L90 413 L99 432', 'none', '#c5f6ff', 10)
SCREEN = path('M231 413 C232 373 258 351 308 335 C400 307 548 273 622 267 C685 259 717 285 728 331 C742 390 705 444 652 468 C547 512 420 542 316 532 C257 528 228 482 231 439Z', 'url(#screen)', '#081923', 12)
LOGO = '<g data-part="logo" clip-path="url(#logo-crop)"><use href="#brand-raster"/></g>'
LOGO_SOURCE = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="260 42 355 268" width="355" height="268"><defs><clipPath id="logo-crop"><path d="{LOGO_CLIP}"/></clipPath></defs><image clip-path="url(#logo-crop)" href="data:image/png;base64,{PHOTO}" width="912" height="936"/></svg>'
logo_png = ROOT/'assets/png/logo-from-adopted.png'
if logo_png.exists():
    logo_data = base64.b64encode(logo_png.read_bytes()).decode()
    DEFS = DEFS.replace('</defs>', f'<image id="brand-raster" href="data:image/png;base64,{logo_data}" x="260" y="42" width="355" height="268"/></defs>')
else:
    DEFS = DEFS.replace('</defs>', f'<image id="brand-raster" href="data:image/png;base64,{PHOTO}" x="0" y="0" width="912" height="936"/></defs>')

def eyes(kind):
    white = '#fff'
    left = '<ellipse cx="371" cy="415" rx="31" ry="39" transform="rotate(-14 371 415)" fill="#fff" stroke="#0b2432" stroke-width="7"/>'
    right = '<ellipse cx="611" cy="358" rx="31" ry="39" transform="rotate(-14 611 358)" fill="#fff" stroke="#0b2432" stroke-width="7"/>'
    mouth = path('M462 449 C479 477 531 470 549 429', 'none', '#49a0b8', 12)
    cheeks = '<ellipse cx="336" cy="491" rx="24" ry="8" transform="rotate(-24 336 491)" fill="#b5546d" opacity=".85"/><ellipse cx="677" cy="412" rx="22" ry="12" transform="rotate(-15 677 412)" fill="#b5546d" opacity=".85"/>'
    if kind in ('smile','happy'):
        left = path('M341 425 Q365 376 394 411', 'none', white, 15)
        right = path('M581 370 Q606 324 635 356', 'none', white, 15)
    if kind == 'happy':
        mouth = path('M461 442 Q506 456 551 418 Q547 485 510 486 Q475 492 461 442Z', '#fff', '#fff', 5)
    elif kind == 'thinking':
        left = path('M341 411 L389 399', 'none', white, 13)
        right = path('M585 352 L628 341', 'none', white, 13)
        mouth = path('M487 463 L523 454', 'none', '#9bd6e7', 10)
    elif kind in ('worried','sorry'):
        left = path('M341 405 Q369 427 394 417', 'none', white, 13)
        right = path('M582 368 Q607 355 629 331', 'none', white, 13)
        mouth = path('M482 469 Q509 438 537 452', 'none', '#90cddd', 10)
        if kind == 'sorry':
            mouth = path('M489 463 L519 455', 'none', '#90cddd', 9)
    elif kind == 'surprised':
        mouth = '<ellipse cx="510" cy="453" rx="18" ry="25" transform="rotate(-14 510 453)" fill="#fff"/>'
    elif kind == 'wink':
        left = path('M335 438 C326 413 337 388 358 382 C382 374 402 395 407 418 Q410 440 390 428 Q369 413 349 442 Q339 452 335 438Z',white,'#0b2432',7)
    if kind == 'thinking':
        mouth = '<circle cx="479" cy="456" r="7" fill="#a2dce9"/><circle cx="503" cy="450" r="7" fill="#a2dce9"/><circle cx="527" cy="444" r="7" fill="#a2dce9"/>'
    return '<g data-part="gaze"><g data-part="eyes">' + left + right + '</g></g><g data-part="mouth">' + mouth + '</g><g data-part="cheeks">' + cheeks + '</g>'

FACE = ''.join(group(eyes(key), data_expression=key, display='inline' if key=='normal' else 'none') for key in EXPRESSIONS)
HEAD = EAR_BACK + SHELL + LOGO + SCREEN + FACE + EAR_LEFT
BACK_HEAD = EAR_BACK + SHELL + EAR_LEFT
SIDE_HEAD = path('M392 42 C544 31 653 124 677 278 C700 433 647 563 523 597 C404 631 301 566 278 437 C251 281 264 105 392 42Z')
SIDE_HEAD += path('M633 244 C670 289 678 364 655 419 L634 452 C616 411 614 324 633 244Z', 'url(#screen)', '#081923', 11)
SIDE_HEAD += path('M380 268 C325 276 305 320 317 385 C326 434 365 460 409 448 C451 436 470 388 456 335 C445 292 415 265 380 268Z','url(#blue)')
SIDE_HEAD += path('M339 311 C328 343 338 402 366 416', 'none', '#66dcff', 10)

TORSO = path('M392 581 C460 552 551 548 601 570 C634 607 659 671 655 718 C652 766 610 795 556 804 C478 819 401 797 376 755 C354 713 361 622 392 581Z')
TORSO += path('M390 738 C410 790 541 807 608 766', 'none', '#b8e3ed', 10)
CHEST = path('M424 579 C475 580 537 569 578 562 L592 638 Q599 678 565 687 L478 702 Q449 704 443 676Z','url(#blue)','#0873c2',8)
CHEST += path('M459 644 Q509 672 565 634', 'none', '#b1f5ff', 11)
LEFT_FOOT = path('M353 779 C335 792 320 815 315 833 C288 849 276 873 282 895 C296 929 383 925 432 906 C457 898 465 879 455 859 Q442 836 425 830 L443 794Z')
LEFT_FOOT += path('M307 889 Q364 904 427 885', 'none', '#b9e3ed', 10)
RIGHT_FOOT = path('M564 789 L554 833 C549 856 551 890 573 899 C620 917 709 909 723 883 C737 855 709 828 680 821 Q663 788 639 773Z')
RIGHT_FOOT += path('M578 883 Q639 900 704 876', 'none', '#b9e3ed', 10)
LEFT_ARM = path('M389 615 C347 613 301 635 274 666 L304 711 C333 691 359 681 382 674Z') + path('M269 662 C223 647 177 677 160 716 C140 764 165 806 207 820 C246 837 289 818 306 793 L318 780 L332 791 Q345 767 330 736 C320 702 298 674 269 662Z')
LEFT_ARM += path('M177 759 C187 798 233 809 267 787', 'none', '#b5e0eb', 10)
RIGHT_DOWN = '<g transform="translate(936 0) scale(-1 1)">' + LEFT_ARM + '</g>'
WAVE = path('M610 578 C655 600 705 586 746 537 L780 567 C759 626 701 653 642 642Z')
WAVE += path('M757 486 C785 446 835 447 875 473 C915 500 922 545 897 584 C869 624 823 639 782 614 Q749 596 751 558 Q733 539 744 516 C746 504 751 494 757 486Z')
WAVE += path('M775 538 Q778 594 823 604 Q862 613 887 581', 'none', '#b0dbe7', 12)

def right_pose(pose):
    if pose=='wave': return WAVE
    if pose=='point':
        return path('M612 591 Q688 593 742 565 L767 610 Q692 659 631 645Z') + path('M744 564 Q775 548 802 555 L868 533 Q891 528 897 546 Q898 563 876 572 L840 587 Q875 588 876 608 Q872 633 838 635 L785 634 Q748 623 744 594Z')
    if pose=='explain':
        return path('M612 598 Q683 623 740 585 L766 621 Q699 671 632 646Z') + path('M744 588 Q764 572 787 581 L798 562 Q808 544 821 556 L838 579 Q872 573 890 593 Q908 614 881 636 Q837 668 786 644 Q750 629 744 608Z')
    if pose=='think': return '<g transform="translate(35 60) rotate(-32 620 590)">'+WAVE+'</g>'
    if pose=='cheer': return '<g transform="rotate(-12 630 590)">'+WAVE+'</g>'
    if pose=='inspect': return '<g transform="translate(-10 28) rotate(26 630 590)">'+right_pose('point')+'</g>'
    return RIGHT_DOWN

def pose_markup(pose, view):
    back=view=='back'
    head=BACK_HEAD if back else SIDE_HEAD if view=='side' else HEAD
    if view=='three-quarter': head='<g transform="translate(70 8) skewY(-2) scale(.88 1)">'+head+'</g>'
    legs=group(LEFT_FOOT,data_part='left-foot')+group(RIGHT_FOOT,data_part='right-foot')
    if pose=='sit': legs=group('<g transform="translate(-60 5) rotate(15 380 850)">'+LEFT_FOOT+'</g>',data_part='left-foot')+group('<g transform="translate(55 0) rotate(-12 630 850)">'+RIGHT_FOOT+'</g>',data_part='right-foot')
    left=LEFT_ARM
    if pose=='cheer':left='<g transform="translate(930 0) scale(-1 1)">'+WAVE+'</g>'
    torso=TORSO+('' if back else CHEST)
    upper=group(right_pose(pose),data_part='right-arm')+group(left,data_part='left-arm')+group(torso,data_part='body')+group(head,data_part='head')
    # お辞儀は前へうつむく投影と手を前で揃える動作。全身を横へ回すだけにはしない。
    if pose=='bow':
        upper=group(torso,data_part='body')+group('<g transform="translate(-145 45)">'+RIGHT_DOWN+'</g>',data_part='right-arm')
        upper+=group('<g transform="translate(145 45)">'+LEFT_ARM+'</g>',data_part='left-arm')
        upper+=group('<g transform="translate(0 135) scale(1 .78)">'+head+'</g>',data_part='head')
    if pose=='sit':upper='<g transform="translate(0 90)">'+upper+'</g>'
    if pose=='clap':
        upper=group(torso,data_part='body')+group('<g transform="translate(-145 -65)">'+RIGHT_DOWN+'</g>',data_part='right-arm')
        upper+=group('<g transform="translate(145 -65)">'+LEFT_ARM+'</g>',data_part='left-arm')+group(head,data_part='head')
    return legs+upper

def svg(expression='normal',pose='normal',view='front',master=False):
    if master:
        content=''.join(group(''.join(group(pose_markup(p,v),data_pose=p,display='inline' if p==pose else 'none') for p in POSES),data_view=v,display='inline' if v==view else 'none') for v in VIEWS)
    else:
        content=pose_markup(pose,view)
        for key in EXPRESSIONS:
            content=content.replace(f'data-expression="{key}" display="'+('inline' if key=='normal' else 'none')+'"', f'data-expression="{key}" display="'+('inline' if key==expression else 'none')+'"')
    # 同じSVG内で参照IDを重複させない。再利用部品は各インスタンスでさらに接頭辞を付ける。
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-90 -80 1100 1100" width="1024" height="1024" role="img" aria-labelledby="title desc">
<title id="title">カクイチクン：{VIEWS[view]}・{EXPRESSIONS[expression]}・{POSES[pose]}</title>
<desc id="desc">採用済み画像を基準にしたSVG。ロゴは採用画像の画素をそのまま保持。斜め・側面・背面は暫定案。</desc>
{DEFS}<g data-part="character">{content}</g></svg>'''

def main():
    destination=ROOT/'assets/svg'
    destination.mkdir(parents=True,exist_ok=True)
    (destination/'logo-from-adopted.svg').write_text(LOGO_SOURCE,encoding='utf-8')
    (destination/'kakuichi-robo.svg').write_text(svg(master=True),encoding='utf-8')
    variants=[('front-normal','normal','normal','front'),('front-smile','smile','normal','front'),('reference','wink','wave','front')]
    variants += [(v,'normal','normal',v) for v in VIEWS if v!='front']
    variants += [('expression-'+e,e,'normal','front') for e in EXPRESSIONS]
    variants += [('pose-'+p,'thinking' if p=='think' else 'happy' if p in ('cheer','clap') else 'sorry' if p=='bow' else 'normal',p,'front') for p in POSES if p!='normal']
    for name,e,p,v in variants:(destination/(name+'.svg')).write_text(svg(e,p,v),encoding='utf-8')
    manifest={'version':'1.3.1','expressions':EXPRESSIONS,'poses':POSES,'views':VIEWS,
              'provisionalViews':['three-quarter','side','back'],'variants':[{'file':n,'expression':e,'pose':p,'view':v} for n,e,p,v in variants]}
    (ROOT/'assets/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'{len(variants)}種類の静的SVGと共通マスターを生成しました。')

if __name__=='__main__':main()
