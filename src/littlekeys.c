// Little Keys 2.1.3: native Win32, no network or external runtime.
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0601
#include <windows.h>
#include <mmsystem.h>
#include <stdint.h>
#include <wchar.h>
#include <string.h>

static HWND win;
static HHOOK hook;
static HINSTANCE inst;
static HBITMAP image, mascot; static int loaded=-1;
static HDC canvas,source;
static HBITMAP buffer;
enum { MODE_COUNT=11, FLAG_MODE=10, FLAG_COUNT=20, MASCOT_ID=1161 };
static int cw,ch,mode,idx[MODE_COUNT]={0,0,0,0,6},automatic=1,muted,paused,timed;
static DWORD modeAt,lastInput,sessionAt,keyAt;
static WCHAR keyText[96];
static BYTE held[256], hookHeld[256];
static int points,dragging,lastX,lastY;
struct Mark {int x,y,px,py,c;};
static struct Mark marks[1500];
static int nextMark;
static const int first[]={0,6,14,123,25,32,91,101,109,121,141};
static const int count[]={6,8,6,18,7,59,10,8,12,1,FLAG_COUNT};
static const COLORREF bg=RGB(38,51,66), panel=RGB(67,84,102), ink=RGB(229,235,238);
static const COLORREF colors[]={RGB(176,126,133),RGB(112,155,172),RGB(192,163,112),RGB(132,166,134),RGB(158,140,183)};
static DWORD now(){return GetTickCount();}
static int elapsed(DWORD a,DWORD b,DWORD ms){return a-b>=ms;}
static int current(){return paused?122:first[mode]+idx[mode];}
static void repaint(){InvalidateRect(win,0,FALSE);}
static void paintrect(HDC dc,int x,int y,int w,int h,COLORREF c){
    RECT r={x,y,x+w,y+h}; HBRUSH b=CreateSolidBrush(c); FillRect(dc,&r,b);DeleteObject(b);
}
static void text(HDC dc,const WCHAR *s,RECT r,int size,COLORREF c,int bold){
    HFONT f=CreateFontW(-size,0,0,0,bold?FW_BOLD:FW_NORMAL,0,0,0,DEFAULT_CHARSET,OUT_DEFAULT_PRECIS,CLIP_DEFAULT_PRECIS,ANTIALIASED_QUALITY,DEFAULT_PITCH,L"Segoe UI");
    HGDIOBJ old=SelectObject(dc,f); SetBkMode(dc,TRANSPARENT); SetTextColor(dc,c);
    DrawTextW(dc,s,-1,&r,DT_CENTER|DT_VCENTER|DT_SINGLELINE|DT_NOPREFIX|DT_END_ELLIPSIS); SelectObject(dc,old);DeleteObject(f);
}
static void layout(int *x,int *y,int *w,int *h){
    int room=ch-ch/7, side=cw/4;
    if(side>room/2)side=room/2;
    int avail=cw-side;
    *w=avail; *h=avail*384/640;
    if(*h>room){*h=room;*w=room*640/384;}
    *x=(avail-*w)/2;*y=(room-*h)/2;
}
static void draw(){
    int x,y,w,h,n=current(); layout(&x,&y,&w,&h);
    paintrect(canvas,0,0,cw,ch,bg);
    if(n!=loaded){if(image)DeleteObject(image);image=(HBITMAP)LoadImageW(inst,MAKEINTRESOURCEW(1000+n),IMAGE_BITMAP,0,0,LR_CREATEDIBSECTION);loaded=n;}
    if(image){
        HGDIOBJ old=SelectObject(source,image);BITMAP bm;GetObject(image,sizeof(bm),&bm);
        SetStretchBltMode(canvas,HALFTONE);SetBrushOrgEx(canvas,0,0,0);
        StretchBlt(canvas,x,y,w,h,source,0,0,bm.bmWidth,bm.bmHeight,SRCCOPY);SelectObject(source,old);
    }
    // Dedicated sidebar outside the interactive scene, visible even during pause.
    if(mascot){
        int room=ch-ch/7, side=cw/4;
        if(side>room/2)side=room/2;
        HGDIOBJ old=SelectObject(source,mascot);
        SetStretchBltMode(canvas,HALFTONE);SetBrushOrgEx(canvas,0,0,0);
        StretchBlt(canvas,cw-side,(room-2*side)/2,side,2*side,source,0,0,240,480,SRCCOPY);
        SelectObject(source,old);
    }
    if(mode==9&&!paused){
        for(int i=0;i<points;i++){
            struct Mark *p=&marks[i];
            int a=x+p->x*w/640,b=y+p->y*h/384;
            HPEN pen=CreatePen(PS_SOLID,w/100+3,colors[p->c]);HGDIOBJ old=SelectObject(canvas,pen);
            MoveToEx(canvas,x+p->px*w/640,y+p->py*h/384,0);LineTo(canvas,a,b);LineTo(canvas,a+1,b);
            SelectObject(canvas,old);DeleteObject(pen);
        }
    }
    // Subtle version indicator lets parents verify the staged update.
    RECT version={cw*87/100,ch-ch/7,cw,ch};
    text(canvas,L"2.1.3",version,ch/45+5,RGB(154,171,184),0);
    if(keyText[0]){
        RECT r={cw/10,ch-ch/7,cw*85/100,ch};
        paintrect(canvas,r.left+cw/20,r.top+3,r.right-r.left-cw/10,r.bottom-r.top-6,panel);
        text(canvas,keyText,r,ch/20+8,ink,1);
    }
}
#pragma pack(push,1)
struct Wave{char riff[4];DWORD len;char wave[4],fmt[4];DWORD fmtsize;WORD format,channels;DWORD rate,bytes;WORD align,bits;char data[4];DWORD size;short samples[2400];};
#pragma pack(pop)
static struct Wave notes[8];
static void sounds(){
    const int freq[]={262,294,330,349,392,440,494,523};
    for(int n=0;n<8;n++){
        struct Wave *p=&notes[n];memcpy(p->riff,"RIFF",4);memcpy(p->wave,"WAVE",4);memcpy(p->fmt,"fmt ",4);memcpy(p->data,"data",4);
        p->len=sizeof(*p)-8;p->fmtsize=16;p->format=1;p->channels=1;p->rate=16000;p->bytes=32000;p->align=2;p->bits=16;p->size=4800;
        for(int i=0;i<2400;i++){
            int t=(i*freq[n]*256/16000)&255;
            int tri=t<64?t:t<192?128-t:t-256;
            int env=i<160?i:((2400-i)*160/2240);
            p->samples[i]=(short)(tri*env/8);
        }
    }
}
static void tone(int n){if(!muted)PlaySoundW((LPCWSTR)&notes[(n%8+8)%8],0,SND_MEMORY|SND_ASYNC|SND_NODEFAULT);}
static void namekey(UINT k,LPARAM lp){
    const WCHAR *s=0;
    switch(k){case VK_SPACE:s=L"ПРОБІЛ";break;case VK_RETURN:s=L"ENTER";break;case VK_ESCAPE:s=L"ESC";break;
    case VK_BACK:s=L"BACKSPACE";break;case VK_LEFT:s=L"←";break;case VK_RIGHT:s=L"→";break;
    case VK_UP:s=L"↑";break;case VK_DOWN:s=L"↓";break;case VK_TAB:s=L"TAB";break;
    case VK_LWIN:case VK_RWIN:s=L"WIN";break;case VK_SHIFT:case VK_LSHIFT:case VK_RSHIFT:s=L"SHIFT";break;
    case VK_CONTROL:case VK_LCONTROL:case VK_RCONTROL:s=L"CTRL";break;case VK_MENU:case VK_LMENU:case VK_RMENU:s=L"ALT";break;}
    if(s)lstrcpynW(keyText,s,96);
    else if(k>=VK_F1&&k<=VK_F24)wsprintfW(keyText,L"F%d",k-VK_F1+1);
    else if(k>=L'0'&&k<=L'9'){keyText[0]=(WCHAR)k;keyText[1]=0;}
    else {
        BYTE state[256]={0};WCHAR out[8]={0};GetKeyboardState(state);
        int n=ToUnicodeEx(k,(lp>>16)&255,state,out,7,0,GetKeyboardLayout(0));
        if(n==1 && out[0]>=32){keyText[0]=out[0];keyText[1]=0;CharUpperBuffW(keyText,1);}
        else if(k>=L'A'&&k<=L'Z'){keyText[0]=(WCHAR)k;keyText[1]=0;}
        else if(!GetKeyNameTextW((LONG)lp,keyText,96))wsprintfW(keyText,L"KEY %u",k);
    }
    keyAt=now();
}
static void setmode(int m,int a){mode=m;automatic=a;modeAt=now();paused=0;dragging=0;repaint();}
static int parent(UINT k){
    if(!(GetAsyncKeyState(VK_CONTROL)&0x8000)||!(GetAsyncKeyState(VK_SHIFT)&0x8000))return 0;
    if(k==VK_F5||k=='Q'){DestroyWindow(win);return 1;}
    if(k==VK_F12){setmode(4,0);return 1;}
    if(k==VK_F11){setmode(mode,1);return 1;}
    if(k>=VK_F1&&k<=VK_F10){setmode(k-VK_F1,0);return 1;}
    switch(k){
    case 'F':setmode(FLAG_MODE,0);return 1;
    case 'M':muted=!muted;if(muted)PlaySoundW(0,0,0);break;
    case 'P':paused=!paused;sessionAt=now();modeAt=sessionAt;break;
    case 'T':timed=!timed;sessionAt=now();break;
    case 'C':if(mode==9){points=nextMark=0;}break;
    default:return 0;
    } repaint();return 1;
}
static void mark(int x,int y,int px,int py){
    if(x<40||x>600||y<66||y>310)return;
    if(px<40||px>600||py<66||py>310){px=x;py=y;}
    if(points<1500)points++;
    marks[nextMark]=(struct Mark){x,y,px,py,nextMark%5};nextMark=(nextMark+1)%1500;
}
static void action(UINT k,int mx,int my,int mouse){
    if(paused)return;
    DWORD t=now(); if(!elapsed(t,lastInput,80))return;
    if(automatic&&elapsed(t,modeAt,90000)){mode=(mode+1)%MODE_COUNT;modeAt=t;}
    lastInput=t;
    int x=0,y=0,w=0,h=0;layout(&x,&y,&w,&h);
    if(mouse){if(w<=0||h<=0||mx<x||mx>=x+w||my<y||my>=y+h)return;mx=(mx-x)*640/w;my=(my-y)*384/h;}
    int n=idx[mode];
    if(mode==9){if(!mouse){mx=80+(int)(t%470);my=85+(int)((t/11)%200);}mark(mx,my,mx,my);}
    else if(mode==1){n=mouse?(mx-58)*8/524:(k>='1'&&k<='8'?k-'1':n+1);if(n<0)n=0;idx[mode]=n%8;}
    else if(mode==4){
        if(mouse){const int bx[]={170,320,472,220,370,490},by[]={125,116,132,230,224,246};int best=2704;n=-1;for(int i=0;i<6;i++){int dx=mx-bx[i],dy=my-by[i];int d=dx*dx+dy*dy;if(d<best){best=d;n=i;}}if(n<0)return;}else n=(n+1)%6; if(!mouse&&idx[mode]==6)n=0;idx[mode]=n;
    }
    else if(mode==6){idx[mode]=(k>='1'&&k<='9'&&!mouse)?k-'1':(k=='0'&&!mouse?9:(n+1)%10);}
    else if(mode==8){
        // Original paired screens: first variant of each shape, then same prompt with correct answer highlighted.
        int prompt=(n/2)%6, choice=-1;
        if(mouse){if(my<199||my>315)return;if(mx>=113&&mx<=238)choice=0;else if(mx>=258&&mx<=383)choice=1;else if(mx>=403&&mx<=528)choice=2;else return;}
        else if(k>='1'&&k<='3')choice=k-'1';
        else if(k==VK_LEFT)choice=0;else if(k==VK_DOWN)choice=1;else if(k==VK_RIGHT)choice=2;
        const int right[]={1,0,2,1,2,0};
        if(n&1)idx[mode]=(n+1)%12;
        else if(choice==right[prompt])idx[mode]=n+1;else return;
    } else idx[mode]=(n+1)%count[mode];
    tone(idx[mode]);repaint();
}
static LRESULT CALLBACK keyhook(int code,WPARAM wp,LPARAM lp){
    if(code>=0&&GetForegroundWindow()==win){
        KBDLLHOOKSTRUCT *e=(KBDLLHOOKSTRUCT*)lp;UINT k=e->vkCode;
        // Suppress OS navigation only while our window is foreground. Parent F5 always available.
        if(k<256 && (wp==WM_KEYUP||wp==WM_SYSKEYUP) && hookHeld[k]){hookHeld[k]=0;return 1;}
        if(k==VK_LWIN||k==VK_RWIN||((e->flags&LLKHF_ALTDOWN)&&(k==VK_TAB||k==VK_F4||k==VK_ESCAPE||k==VK_SPACE))||
           (k==VK_ESCAPE&&(GetAsyncKeyState(VK_CONTROL)&0x8000))){
            if(k<256){
                if(wp==WM_KEYUP||wp==WM_SYSKEYUP)hookHeld[k]=0;
                else if(!hookHeld[k]){hookHeld[k]=1;PostMessageW(win,WM_APP+1,k,(e->scanCode<<16));}
            }
            return 1;
        }
    }return CallNextHookEx(hook,code,wp,lp);
}
static LRESULT CALLBACK wnd(HWND h,UINT msg,WPARAM wp,LPARAM lp){
    switch(msg){
    case WM_SIZE:{
        HDC dc=GetDC(h);cw=LOWORD(lp);ch=HIWORD(lp);
        if(cw&&ch){HBITMAP b=CreateCompatibleBitmap(dc,cw,ch);if(b){HGDIOBJ old=SelectObject(canvas,b);if(buffer)DeleteObject(old);buffer=b;}}
        ReleaseDC(h,dc);return 0;}
    case WM_PAINT:{PAINTSTRUCT p;HDC dc=BeginPaint(h,&p);if(buffer){draw();BitBlt(dc,0,0,cw,ch,canvas,0,0,SRCCOPY);}EndPaint(h,&p);return 0;}
    case WM_ERASEBKGND:return 1;
    case WM_KEYDOWN:case WM_SYSKEYDOWN:case WM_APP+1:
        if(msg!=WM_APP+1 && (lp&(1L<<30)))return 0;
        if(wp<256&&held[wp]&&msg!=WM_APP+1)return 0;
        if(wp<256&&msg!=WM_APP+1)held[wp]=1;
        if(parent((UINT)wp))return 0;
        namekey((UINT)wp,lp);repaint();
        if(wp!=VK_SHIFT&&wp!=VK_CONTROL&&wp!=VK_MENU&&wp!=VK_LSHIFT&&wp!=VK_RSHIFT&&wp!=VK_LCONTROL&&wp!=VK_RCONTROL&&wp!=VK_LMENU&&wp!=VK_RMENU)
            action((UINT)wp,0,0,0);
        return 0;
    case WM_KEYUP:case WM_SYSKEYUP:if(wp<256)held[wp]=0;return 0;
    case WM_KILLFOCUS:memset(held,0,sizeof(held));memset(hookHeld,0,sizeof(hookHeld));dragging=0;return 0;
    case WM_LBUTTONDOWN:
        SetFocus(h);action(0,(short)LOWORD(lp),(short)HIWORD(lp),1);
        if(mode==9&&!paused){dragging=1;SetCapture(h);lastX=(short)LOWORD(lp);lastY=(short)HIWORD(lp);}return 0;
    case WM_RBUTTONDOWN:action(0,(short)LOWORD(lp),(short)HIWORD(lp),1);return 0;
    case WM_LBUTTONUP:case WM_CAPTURECHANGED:dragging=0;if(msg==WM_LBUTTONUP)ReleaseCapture();return 0;
    case WM_MOUSEMOVE:if(dragging&&mode==9&&!paused&&(wp&MK_LBUTTON)){
        int x,y,w,hh,mx=(short)LOWORD(lp),my=(short)HIWORD(lp);layout(&x,&y,&w,&hh);
        if(w&&hh){mark((mx-x)*640/w,(my-y)*384/hh,(lastX-x)*640/w,(lastY-y)*384/hh);lastX=mx;lastY=my;lastInput=now();repaint();}
    }return 0;
    case WM_TIMER:{DWORD t=now();int change=0;if(keyText[0]&&elapsed(t,keyAt,2000)){keyText[0]=0;change=1;}
        if(timed&&!paused&&elapsed(t,sessionAt,600000)){paused=1;dragging=0;change=1;}if(change)repaint();return 0;}
    case WM_CLOSE:return 0;
    case WM_SYSCOMMAND:if((wp&0xfff0)==SC_CLOSE||(wp&0xfff0)==SC_KEYMENU||(wp&0xfff0)==SC_MINIMIZE)return 0;break;
    case WM_DESTROY:KillTimer(h,1);if(hook)UnhookWindowsHookEx(hook);PlaySoundW(0,0,0);PostQuitMessage(0);return 0;
    }return DefWindowProcW(h,msg,wp,lp);
}
int WINAPI WinMain(HINSTANCE h,HINSTANCE prev,LPSTR cmd,int show){
    inst=h; sounds(); canvas=CreateCompatibleDC(0);source=CreateCompatibleDC(0);
    if(!canvas||!source)return 3;
    mascot=(HBITMAP)LoadImageW(inst,MAKEINTRESOURCEW(MASCOT_ID),IMAGE_BITMAP,0,0,LR_CREATEDIBSECTION);
    if(!mascot)return 4;
    WNDCLASSW cls={0};cls.lpfnWndProc=wnd;cls.hInstance=h;cls.hCursor=LoadCursorW(0,IDC_ARROW);cls.lpszClassName=L"LittleKeys21";
    if(!RegisterClassW(&cls))return 1;
    win=CreateWindowExW(WS_EX_TOPMOST,cls.lpszClassName,L"Little Keys 2.1.3",WS_POPUP,0,0,GetSystemMetrics(SM_CXSCREEN),GetSystemMetrics(SM_CYSCREEN),0,0,h,0);
    if(!win)return 2;
    ShowWindow(win,SW_SHOW);SetForegroundWindow(win);SetFocus(win);
    hook=SetWindowsHookExW(WH_KEYBOARD_LL,keyhook,h,0);
    modeAt=sessionAt=now();SetTimer(win,1,250,0);UpdateWindow(win);
    MSG msg;while(GetMessageW(&msg,0,0,0)>0){TranslateMessage(&msg);DispatchMessageW(&msg);}
    DeleteDC(canvas);DeleteDC(source);if(buffer)DeleteObject(buffer);if(image)DeleteObject(image);if(mascot)DeleteObject(mascot);return 0;
}
