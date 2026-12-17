from browser_helpers import *
import csv,json,sys
from playwright.sync_api import TimeoutError
BASE=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT
rows=[]; results={}; widths=[320,375,768,1024,1440,1920]
# One actual assertion per scenario, recorded against both versions.
def style(page,sel,prop):return page.locator(sel).first.evaluate('(e,p)=>getComputedStyle(e)[p]',prop)
def token(page,t):return page.evaluate('(t)=>{const e=document.createElement("span");e.style.color=`var(${t})`;document.body.append(e);const c=getComputedStyle(e).color;e.remove();return c}',t)
def match(page,s,t,prop='backgroundColor'):return style(page,s,prop)==token(page,t)
def contrast(f,b):
 import re
 def lum(c):
  rgb=[int(x) for x in re.findall(r'\d+',c)[:3]];a=[x/255 for x in rgb];return sum(y*z for y,z in zip([.2126,.7152,.0722],[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a]))
 a,z=sorted([lum(f),lum(b)]);return (z+.05)/(a+.05)
def pair(page,s):return contrast(style(page,s,'color'),style(page,s,'backgroundColor'))
def no_overflow(p):return p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
def focus(p,s):p.locator(s).first.focus();return p.locator(s).first.evaluate('e=>e===document.activeElement')
def keyfocus(p,s):
 p.keyboard.press('Tab');p.locator(s).first.focus();return p.locator(s).first.evaluate('e=>e.matches(":focus-visible")')
def hover(p,s):p.locator(s).first.hover(timeout=1500);p.wait_for_timeout(190)
def init(p,t):
 if t=='dark':p.locator('#theme-toggle').click();p.wait_for_timeout(200)
def btn(s):return '#buttons .ui-button--'+s
P=btn('primary');D=btn('danger');E='#user-email';N='#user-name';S='#switch-autosave';L='#switch-locked';A='.alerts-stack > .ui-alert';V='.legacy-widget .legacy-action';C='.ui-card--featured';G='.ui-card .ui-tag--danger';W='.ui-card .ui-alert--warning'
def check(p,c):return c
# each scenario is executed on pristine page at the specified width and theme; reuse pages for speed via set_content in separate cases only when necessary
cases=[]
def case(f,v,s,t,w,expected,fn):cases.append((f,v,s,t,w,expected,fn))
case('button','primary','default','light',1440,'Фон совпадает с --color-accent',lambda p:match(p,P,'--color-accent'))
case('button','primary','focus-visible','dark',375,'Видимая обводка клавиатурного фокуса',lambda p:keyfocus(p,P) and style(p,P,'outlineStyle')=='solid')
case('button','danger','hover','light',768,'Цвет hover соответствует --color-danger-hover',lambda p:(hover(p,D),match(p,D,'--color-danger-hover'))[-1])
case('button','secondary','disabled','dark',320,'Нативный disabled блокирует фокус и hover',lambda p:disabled_variant(p))
case('field','email','untouched-invalid','light',1440,'Пустое поле нейтрально до ввода',lambda p:p.locator(E).get_attribute('aria-invalid') is None and match(p,E,'--color-control-border','borderTopColor'))
case('field','email','invalid-after-blur','dark',375,'После blur aria-invalid=true, граница danger и пояснение',lambda p:invalid(p,E))
case('card','featured','long-text','light',320,'Длинный заголовок не расширяет viewport',lambda p:no_overflow(p) and p.locator(C).evaluate('e=>e.scrollWidth<=e.clientWidth+1'))
case('card','default','nested-alert','dark',375,'Вложенный абзац наследует цвет warning, размер 13.28px',lambda p:style(p,W+' p','color')==style(p,W,'color') and abs(float(style(p,W+' p','fontSize')[:-2])-13.28)<.1)
case('tag','danger','static','light',375,'Метка имеет семантический фон и не имитирует действие',lambda p:(hover(p,G),match(p,G,'--color-danger-bg') and style(p,G,'cursor')!='pointer')[-1])
case('alert','warning','dark-contrast','dark',375,'Контраст текста предупреждения >=4.5:1',lambda p:pair(p,'.alerts-stack .ui-alert--warning')>=4.5)
case('switch','enabled','keyboard-space','light',375,'Фокус и Space переключают checkbox',lambda p:space(p))
case('switch','disabled','tab-skip','dark',375,'Disabled не получает фокус и не меняет состояние',lambda p:not focus(p,L) and p.locator(L).is_disabled() and not p.locator(L).is_checked())
case('dialog','open','modal-focus','light',1024,'Нативный :modal, фон не получает фокус',lambda p:modal(p))
case('dialog','closed','escape-focus-return','dark',375,'Escape закрывает и возвращает фокус',lambda p:escape(p))
for t in ['light','dark']:
 for w in widths:case('layout','all','viewport',t,w,'document.scrollWidth <= innerWidth + 1',no_overflow)
for v,tk in [('primary','accent'),('danger','danger-action')]:
 case('button',v,'default','dark',1440,'Фон и текст из токенов, контраст >=4.5:1',lambda p,v=v,tk=tk:match(p,btn(v),'--color-'+tk) and pair(p,btn(v))>=4.5)
case('button','ghost','hover','dark',1024,'Hover получает поверхность alt',lambda p:(hover(p,btn('ghost')),match(p,btn('ghost'),'--color-surface-alt'))[-1])
case('button','secondary','active','light',1440,'При нажатии transform без смещения layout',lambda p:active(p))
case('button','sm-md-lg','sizes','light',1440,'Высоты возрастают: sm < md < lg',lambda p:p.locator('#buttons .ui-button--sm').bounding_box()['height']<p.locator(P).first.bounding_box()['height']<p.locator('#buttons .ui-button--lg').bounding_box()['height'])
case('field','name','invalid-after-blur','light',768,'Пустое имя после blur получает ошибку и пояснение',lambda p:invalid(p,N))
case('field','email','valid-after-error','dark',1024,'Корректный email снимает ошибку и даёт цвет success',lambda p:valid(p))
case('field','form','submit-invalid','light',375,'Submit пустой формы помечает оба поля, фокус на имени',lambda p:submit(p,False))
case('field','form','submit-valid','dark',768,'Корректная форма даёт сообщение об успехе',lambda p:submit(p,True))
case('card','standard','nested-button','light',1440,'Кнопка в карточке сохраняет фон secondary',lambda p:match(p,'.ui-card .ui-button--secondary','--color-surface'))
case('card','featured','unbroken-long-text','dark',320,'Строка 200 символов и кнопка 100 символов не расширяют viewport',lambda p:stress(p))
case('tag','danger','nested','dark',1024,'Вложенный danger tag сохраняет цвет и фон',lambda p:match(p,G,'--color-danger-bg') and match(p,G,'--color-danger','color'))
for v in ['neutral','success','warning','danger']:
 case('tag',v,'contrast','dark',768,'Контраст текста >=4.5:1',lambda p,v=v:pair(p,'#tags .ui-tag--'+v)>=4.5)
for t in ['light','dark']:
 for v in ['info','success','warning','danger']:
  case('alert',v,'contrast',t,1440,'Контраст текста >=4.5:1',lambda p,v=v:pair(p,'.alerts-stack .ui-alert--'+v)>=4.5)
case('alert','info','dismiss-restore','light',1024,'Закрытие 4→3 и восстановление 3→4',lambda p:dismiss(p))
case('switch','enabled','focus-visible','dark',375,'Фокус отображается на track',lambda p:keyfocus(p,S) and style(p,S+' + .ui-switch__track','outlineStyle')=='solid')
case('switch','on','checked','dark',768,'Включённый checkbox окрашивает track акцентом',lambda p:p.locator('#switch-notifications').is_checked() and match(p,'#switch-notifications + .ui-switch__track','--color-accent'))
case('dialog','open','keyboard-enter','dark',320,'Enter открывает, диалог помещается в viewport',lambda p:enter(p))
case('dialog','open','cancel-button','light',768,'Отмена закрывает диалог и возвращает фокус',lambda p:cancel(p))
case('legacy','widget','isolation','dark',1440,'Виджет существует, действие работает, радиус кнопки Atlas не нулевой',lambda p:legacy(p))
case('motion','all','reduced-motion','light',1024,'Переходы отключены при reduce',lambda p:motion(p))
case('button','primary','theme-toggle','light',1440,'При смене темы меняется фон primary',lambda p:theme(p))
case('field','email','focus-visible','light',375,'Обводка поля видна при Tab/фокусе',lambda p:keyfocus(p,E) and style(p,E,'outlineStyle')=='solid')
case('dialog','open','shift-tab','dark',1024,'Shift+Tab не переводит фокус к фоновому элементу',lambda p:shifttab(p))

def disabled_variant(p):
 l=p.locator(btn('secondary')).first;l.evaluate('e=>e.disabled=true');return l.is_disabled() and not focus(p,btn('secondary')) and style(p,btn('secondary'),'cursor')=='not-allowed'
def invalid(p,s):
 l=p.locator(s);l.focus();l.blur();return l.get_attribute('aria-invalid')=='true' and match(p,s,'--color-danger','borderTopColor') and 'Введите' in p.locator('#'+('email-hint' if s==E else 'name-hint')).inner_text()
def valid(p):
 l=p.locator(E);l.focus();l.blur();l.fill('demo@example.com');return l.get_attribute('aria-invalid')=='false' and match(p,E,'--color-success','borderTopColor')
def submit(p,good):
 if good:p.locator(N).fill('Мария');p.locator(E).fill('demo@example.com')
 p.locator('#demo-form button[type=submit]').click(timeout=1500)
 return ('прошли проверку' in p.locator('#form-feedback').inner_text()) if good else (p.locator(N).get_attribute('aria-invalid')=='true' and p.locator(E).get_attribute('aria-invalid')=='true' and p.locator(N).evaluate('e=>e===document.activeElement'))
def space(p):return focus(p,S) and (p.keyboard.press('Space'),p.locator(S).is_checked())[-1]
def modal(p):
 p.locator('#open-dialog').click();d=p.locator('#settings-dialog');p.locator('#theme-toggle').focus();return d.evaluate('e=>e.matches(":modal") && e.contains(document.activeElement)')
def escape(p):
 p.locator('#open-dialog').click();p.keyboard.press('Escape');return not p.locator('#settings-dialog').is_visible() and p.locator('#open-dialog').evaluate('e=>e===document.activeElement')
def active(p):
 l=p.locator(btn('secondary')).first;l.hover();p.mouse.down();p.wait_for_timeout(180);r=style(p,btn('secondary'),'transform');p.mouse.up();return r in ['matrix(1, 0, 0, 1, 0, 0)','none']
def stress(p):
 p.locator(C+' h3').evaluate('e=>e.textContent="Ж".repeat(200)');p.locator(C+' button').evaluate('e=>e.textContent="W".repeat(100)');return no_overflow(p) and p.locator(C).evaluate('e=>e.scrollWidth<=e.clientWidth+1')
def dismiss(p):
 p.locator(A+' .ui-alert__dismiss').first.click();a=p.locator(A).count();p.locator('#restore-alerts').click();return a==3 and p.locator(A).count()==4
def enter(p):
 keyfocus(p,'#open-dialog');p.keyboard.press('Enter');d=p.locator('#settings-dialog');return d.evaluate('e=>e.matches(":modal")') and d.bounding_box()['width']<=320
def cancel(p):
 p.locator('#open-dialog').click();p.locator('#settings-dialog .ui-dialog__actions [value=cancel]').click();return not p.locator('#settings-dialog').is_visible() and p.locator('#open-dialog').evaluate('e=>e===document.activeElement')
def legacy(p):
 p.locator(V).click();return p.locator('.legacy-feedback').count()==1 and p.locator('.legacy-feedback').is_visible() and style(p,P,'borderTopLeftRadius')!='0px' and style(p,V,'borderTopLeftRadius')=='0px'
def motion(p):
 p.emulate_media(reduced_motion='reduce');return style(p,P,'transitionDuration')=='0s' and p.evaluate('getComputedStyle(document.documentElement).scrollBehavior')=='auto'
def theme(p):
 a=style(p,P,'backgroundColor');p.locator('#theme-toggle').click();p.wait_for_timeout(200);return a!=style(p,P,'backgroundColor') and match(p,P,'--color-accent')
def shifttab(p):
 p.locator('#open-dialog').click();p.keyboard.press('Shift+Tab');return p.evaluate('document.activeElement===document.body || document.querySelector("dialog").contains(document.activeElement)') and p.locator('#settings-dialog').evaluate('e=>e.matches(":modal")')

if __name__=='__main__':
 with sync_playwright() as pw:
  b=setup(pw); print('Chromium',b.version,flush=True)
  for i,(f,v,s,t,w,expected,fn) in enumerate(cases,1):
   vals=[]
   for root in [BASE,ROOT]:
    p=page_for(b,root,w);p.set_default_timeout(1200);init(p,t)
    try:out=bool(fn(p));vals.append(('OK' if out else 'FAIL')+': '+('условие выполнено' if out else 'условие не выполнено'))
    except Exception as e:vals.append('FAIL: '+str(e).split('\n')[0][:140])
    p.close()
   rows.append([f,v,s,t,w,expected,*vals,'OK' if vals[1].startswith('OK') else 'FAIL',f'reports/evidence/browser-matrix.log, M{i:02d}'])
   print(f'M{i:02d} {f}/{v}/{s} {t} {w}: {vals[0]} → {vals[1]}',flush=True)
  b.close()
 with (ROOT/'reports/MATRIX_TEMPLATE.csv').open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.writer(f,delimiter=';');writer.writerow('Компонент;Вариант;Состояние;Тема;Ширина_px;Ожидаемое поведение;Факт_до;Факт_после;Статус_OK_FAIL;Доказательство'.split(';'));writer.writerows(rows)
