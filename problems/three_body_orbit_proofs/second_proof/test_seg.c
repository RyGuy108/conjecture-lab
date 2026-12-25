/* sanity tests of the building blocks of cap.c (not part of the proof) */
#define main cap_main
#include "cap.c"
#undef main
static double ub(const arb_t a){ arf_t u; arf_init(u); arb_t b; arb_init(b); arb_abs(b,a); arb_get_ubound_arf(u,b,53); double r=arf_get_d(u,ARF_RND_CEIL); arf_clear(u); arb_clear(b); return r; }
static double lb(const arb_t a){ arf_t u; arf_init(u); arb_t b; arb_init(b); arb_abs(b,a); arb_get_lbound_arf(u,b,53); double r=arf_get_d(u,ARF_RND_FLOOR); arf_clear(u); arb_clear(b); return r; }
int main(int argc,char**argv){
  cert_t C; cert_init(&C); C.type=atoi(argv[1]); C.prec=256;C.n=72;C.pv=128;C.nv=36; double fr=C.type?4:2;
  arb_set_str(C.x,argv[2],256);mid(C.x);arb_set_str(C.y,argv[3],256);mid(C.y);arb_set_str(C.Theta,argv[4],256);arb_div_ui(C.Theta,C.Theta,(int)fr,256);mid(C.Theta);
  gen_nodes(&C,0.135);
  ws_t w; ws_init(&w,&C); srand(argc>5?atoi(argv[5]):1);
  double worstc=0,worstv=0,worst2=0,min2=1e99; int bad=0;
  arb_t t,h; arb_init(t);arb_init(h); arb_ptr e0=_arb_vec_init(8),e1=_arb_vec_init(8),W=_arb_vec_init(64),I=_arb_vec_init(64),z1=_arb_vec_init(8),u=_arb_vec_init(8);
  for(int a=0;a<8;a++)arb_one(I+9*a);
  apri_t P;apri_init(&P);
  for(slong i=0;i<C.N;i+= (C.N/60)+1){
    arb_srcptr z=C.z+8*i; if(!chk_apriori(&P,z,C.H[i],C.sq[i],C.eta+3*i)){bad++;continue;}
    double H=C.H[i]; 
    taylor(&w,z,I,256);
    /* Cauchy bounds against true Taylor coefficients */
    for(int k=0;k<2;k++)for(int c=0;c<2;c++){ for(int m=1;m<C.n;m++){
        double a=lb(w.d[k][c]+m)*pow(H,m)/ub(P.B[2*k+c]); worstc=fmax(worstc,a);
        a=(m+1)*lb(w.d[k][c]+m+1)*pow(H,m)/ub(P.B[4+2*k+c]); worstc=fmax(worstc,a);}
      for(int j=0;j<8;j++)for(int m=1;m<C.nv;m++){ double a=lb(w.D[k][c][j]+m)*pow(H,m)*ub(P.s[j])/ub(P.B[2*k+c]); worstv=fmax(worstv,a);
        a=(m+1)*lb(w.D[k][c][j]+m+1)*pow(H,m)*ub(P.s[j])/ub(P.B[4+2*k+c]); worstv=fmax(worstv,a);} }
    /* second-order remainder */
    arb_set_d(h,C.h[i]); segment_poly(&w,e0,W,z,I,h,256);
    for(int l=0;l<8;l++){ arb_mul_2exp_si(u+l,P.s[l],-3); mid(u+l); if(rand()&1)arb_neg(u+l,u+l); arb_add(z1+l,z+l,u+l,256); mid(z1+l);}
    segment_poly(&w,e1,NULL,z1,NULL,h,256);
    double sg=0; for(int l=0;l<8;l++) sg+=0.125; 
    for(int j=0;j<8;j++){ arb_sub(t,e1+j,e0+j,256); for(int l=0;l<8;l++)arb_submul(t,W+8*j+l,u+l,256); double a=ub(t)/(0.5*8*ub(P.B[j])*sg*sg); worst2=fmax(worst2,a); min2=fmin(min2,a);
      }
  }
  printf("N=%ld apriori_fail=%d  max |c_m|H^m/B=%.3g  max var=%.3g  second-order ratio max=%.3g min=%.3g (all must be <=1)\n",(long)C.N,bad,worstc,worstv,worst2,min2);
  /* conservation: L = sum d_k x v_k, E at nodes */
  double mL=0,mE=0; arb_t E0,E,L; arb_init(E0);arb_init(E);arb_init(L);
  for(slong i=0;i<=C.N;i++){ arb_srcptr z=C.z+8*i; arb_t d[3][4]; arb_zero(E);arb_zero(L);
    for(int k=0;k<3;k++){for(int c=0;c<4;c++){arb_init(d[k][c]);int o=c<2?c:c+2;for(int l=0;l<2;l++)arb_addmul_si(d[k][c],z+2*l+o,DK[k][l],ARF_PREC_EXACT);}
      arb_addmul(L,d[k][0],d[k][3],256);arb_submul(L,d[k][1],d[k][2],256);
      arb_t r;arb_init(r);arb_sqr(r,d[k][0],256);arb_addmul(r,d[k][1],d[k][1],256);arb_rsqrt(r,r,256);arb_sub(E,E,r,256);
      arb_sqr(r,d[k][2],256);arb_addmul(r,d[k][3],d[k][3],256);arb_div_ui(r,r,6,256);arb_add(E,E,r,256);arb_clear(r);}
    if(i==0)arb_set(E0,E); arb_sub(E,E,E0,256); mE=fmax(mE,ub(E)); mL=fmax(mL,ub(L)); for(int k=0;k<3;k++)for(int c=0;c<4;c++)arb_clear(d[k][c]); }
  printf("max |E-E0|=2^%.1f  max|L|=2^%.1f\n",log2(mE),log2(mL));
  /* gradient of the boundary functions by finite differences */
  double gmax=0; for(int ty=0;ty<3;ty++)for(int id=1;id<=(ty==2?3:1);id++){ arb_ptr G=_arb_vec_init(3),dG=_arb_vec_init(24),G2=_arb_vec_init(3),dG2=_arb_vec_init(24);
    int idx=ty==0?id-1:id; arb_srcptr z=C.z+8*(C.N/2); boundary(G,dG,ty,idx,z,256);
    for(int l=0;l<8;l++){ _arb_vec_set(z1,z,8); arb_set_d(t,ldexp(1,-80)); arb_add(z1+l,z1+l,t,256); boundary(G2,dG2,ty,idx,z1,256);
      for(int i=0;i<3;i++){arb_sub(t,G2+i,G+i,256);arb_mul_2exp_si(t,t,80);arb_sub(t,t,dG+8*i+l,256);gmax=fmax(gmax,ub(t));}}}
  printf("boundary gradient check: max error 2^%.1f\n",log2(gmax));
  /* one segment and the end state for comparison with an outside integrator */
  printf("END"); for(int a=0;a<8;a++){char*s=arb_get_str(C.z+8*C.N+a,40,ARB_STR_NO_RADIUS);printf(" %s",s);flint_free(s);} printf("\n");
  slong i=C.N/3; printf("SEG h=%.17g\n",C.h[i]); for(int a=0;a<8;a++){char*s=arb_get_str(C.z+8*i+a,75,ARB_STR_NO_RADIUS),*s2=arb_get_str(C.z+8*i+8+a,75,ARB_STR_NO_RADIUS);printf("%s %s\n",s,s2);}
  return 0; }
