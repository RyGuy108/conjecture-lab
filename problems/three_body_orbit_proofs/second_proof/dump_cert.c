/* writes a certificate (exact numbers as mantissa exponent) for chk.py. usage: dump_cert type x y T logrho out */
#define main cap_main
#include "cap.c"
#undef main
static void wr(FILE*f,const arb_t a){ fmpz_t m,e; fmpz_init(m);fmpz_init(e); arf_get_fmpz_2exp(m,e,arb_midref(a)); fmpz_fprint(f,m);fputc(' ',f);fmpz_fprint(f,e);fputc('\n',f);fmpz_clear(m);fmpz_clear(e);}
static void wd(FILE*f,double d){ arb_t a; arb_init(a); arb_set_d(a,d); wr(f,a); arb_clear(a);}
int main(int c,char**v){ (void)c; cert_t C; cert_init(&C); C.prec=256;C.n=72;C.pv=128;C.nv=36; for(int i=0;i<3;i++)if(!strcmp(v[1],TNAME[i]))C.type=i;
  int fr=C.type?4:2; arb_set_str(C.x,v[2],256);mid(C.x);arb_set_str(C.y,v[3],256);mid(C.y);arb_set_str(C.Theta,v[4],256);arb_div_ui(C.Theta,C.Theta,fr,256);mid(C.Theta);
  double Kw,lr=atof(v[5]); arb_ptr q=_arb_vec_init(3);
  for(int it=0;it<4;it++){ gen_nodes(&C,0.135); gen_newton(&C,q,&Kw); if(fmax(amag(q),fmax(amag(q+1),amag(q+2)))<ldexp(1,(int)lr)/16)break;
    arb_add(C.x,C.x,q,256);mid(C.x);arb_add(C.y,C.y,q+1,256);mid(C.y);arb_add(C.Theta,C.Theta,q+2,256);mid(C.Theta);}
  C.rho=ldexp(1,(int)lr); C.r0=C.rho/(4*Kw);
  FILE*f=fopen(v[6],"w"); fprintf(f,"%s %d %d %d %ld\n",v[1],C.idx,C.n,C.nv,(long)C.N);
  wr(f,C.x);wr(f,C.y);wr(f,C.Theta);wd(f,C.rho);wd(f,C.r0);for(int i=0;i<9;i++)wd(f,C.M[i]);
  for(slong i=0;i<=C.N;i++){ if(i<C.N-1)wd(f,C.h[i]);else if(i==C.N-1)wr(f,C.hlast); wd(f,C.H[i]);wd(f,C.sq[i]);for(int k=0;k<3;k++)wd(f,C.eta[3*i+k]);
    for(int a=0;a<8;a++)wr(f,C.z+8*i+a);for(int a=0;a<64;a++)wr(f,C.Psi+64*i+a);}
  fclose(f); return 0;}
