// Own decoder for the tessellation section of a PRC file (ISO 14739-1): reads one or more PRC_TYPE_TESS_3D meshes.
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
using namespace std;
struct Code{uint32_t type,n,bits,hi,lo;};
static vector<int> look; static vector<Code> tab;
struct Bits{const uint8_t*b;size_t n;size_t p=0;
 inline int bit(){ if((p>>3)>=n){fprintf(stderr,"end of data\n");exit(3);} int v=(b[p>>3]>>(7-(p&7)))&1; ++p; return v;}
 inline uint32_t chr(){uint32_t v=0; for(int i=0;i<8;i++) v=(v<<1)|bit(); return v;}
 uint32_t u(){uint32_t r=0;int c=0; while(bit()){ r|=chr()<<(8*c++);} return r;}
 int32_t s(){uint32_t r=0;int c=0; while(bit()){ r|=chr()<<(8*c++);} if(c<4&&c>0){ int sh=(4-c)*8; return ((int32_t)(r<<sh))>>sh;} return (int32_t)r;}
 string str(){ if(!bit()) return ""; uint32_t n=u(); string s; for(uint32_t i=0;i<n;i++) s.push_back((char)chr()); return s;}
 double d(){
  // prefix code up to 22 bits
  size_t q=p; uint32_t acc=0; int idx=-1;
  for(int i=1;i<=22;i++){ acc=(acc<<1)|bit(); idx=look[(1u<<i)+acc]; if(idx>=0) break; }
  if(idx<0){fprintf(stderr,"bad double code at bit %zu\n",q);exit(4);}
  const Code&c=tab[idx]; uint64_t v=((uint64_t)c.hi<<32)|c.lo; double out;
  if(c.n==2&&c.bits==1&&c.type==1){memcpy(&out,&v,8);return out;}
  if(bit()) v|=1ull<<63;
  if(c.type==1){memcpy(&out,&v,8);return out;}
  if(!bit()){memcpy(&out,&v,8);return out;}
  uint8_t by[8]; memcpy(by,&v,8); // little endian
  uint32_t b4=0; for(int i=0;i<4;i++) b4=(b4<<1)|bit(); by[6]|=b4;
  int cur=5,last=0;
  for(;cur>=last;cur--){
   if(bit()) by[cur]=chr();
   else { int off=bit()<<2; off|=bit()<<1; off|=bit();
    if(off==0){ uint8_t pb=by[cur+1]; for(;cur>=last;cur--) by[cur]=pb; break;}
    else if(off==6){ uint8_t pb=by[cur+1]; last++; for(;cur>=last;cur--) by[cur]=pb; by[cur]=chr(); break;}
    else by[cur]=by[cur+off]; }
  }
  memcpy(&out,by,8); return out; }
};
int main(int a,char**v){
 FILE*f=fopen(v[1],"rb"); uint32_t n; fread(&n,4,1,f); tab.resize(n); fread(tab.data(),20,n,f); fclose(f);
 look.assign(1u<<24,-1); for(uint32_t i=0;i<n;i++) look[(1u<<tab[i].n)+tab[i].bits]=i;
 f=fopen(v[2],"rb"); fseek(f,0,SEEK_END); size_t L=ftell(f); rewind(f); vector<uint8_t> buf(L); fread(buf.data(),1,L,f); fclose(f);
 Bits B{buf.data(),L};
 printf("section code %u\n",B.u());
 // ContentPRCBase: attributes count, name
 uint32_t na=B.u(); printf("n attributes %u\n",na); if(na) return 1;
 int same=B.bit(); printf("name same as current %d\n",same); if(!same){ printf("name '%s'\n",B.str().c_str()); }
 uint32_t nt=B.u(); printf("n tess %u\n",nt);
 for(uint32_t t=0;t<nt;t++){
  uint32_t ty=B.u(); printf("tess %u type %u at bit %zu of %zu\n",t,ty,B.p,L*8);
  if(ty!=172){ printf("not regular TESS_3D\n"); 
    // print next bits
    for(int i=0;i<200;i++) printf("%d",B.bit()); printf("\n"); return 0;}
  int calc=B.bit(); uint32_t nc=B.u(); printf(" is_calculated %d ncoord %u\n",calc,nc);
  vector<double> co(nc); for(uint32_t i=0;i<nc;i++) co[i]=B.d();
  int hf=B.bit(), hl=B.bit(), mr=B.bit(); printf(" faces %d loops %d recalc %d\n",hf,hl,mr);
  if(mr){ uint32_t fl=B.chr(); double cr=B.d(); printf(" flags %u crease %g\n",fl,cr);}
  uint32_t nn=B.u(); printf(" n normal coords %u\n",nn); vector<double> no(nn); for(uint32_t i=0;i<nn;i++) no[i]=B.d();
  uint32_t nw=B.u(); printf(" n wire idx %u\n",nw); for(uint32_t i=0;i<nw;i++) B.u();
  uint32_t ni=B.u(); printf(" n tri idx %u\n",ni); vector<uint32_t> ix(ni); for(uint32_t i=0;i<ni;i++) ix[i]=B.u();
  uint32_t nfc=B.u(); printf(" n face tess %u\n",nfc);
  char nm[200];
  snprintf(nm,200,"%s_%u_coord.f64",v[3],t); f=fopen(nm,"wb"); fwrite(co.data(),8,nc,f); fclose(f);
  snprintf(nm,200,"%s_%u_norm.f64",v[3],t); f=fopen(nm,"wb"); fwrite(no.data(),8,nn,f); fclose(f);
  snprintf(nm,200,"%s_%u_idx.u32",v[3],t); f=fopen(nm,"wb"); fwrite(ix.data(),4,ni,f); fclose(f);
  for(uint32_t k=0;k<nfc;k++){ uint32_t sc=B.u(); uint32_t sl=B.u(); for(uint32_t i=0;i<sl;i++) B.u(); uint32_t sw=B.u(); uint32_t ssw=B.u(); for(uint32_t i=0;i<ssw;i++) B.u(); uint32_t uf=B.u(); uint32_t st=B.u(); uint32_t sst=B.u(); vector<uint32_t> szs(sst); for(auto&x:szs) x=B.u(); uint32_t ntx=B.u(); int vc=B.bit();
    if(k<20) {printf("  face %u code %u lineattr %u sw %u used 0x%x start %u nsizes %u [",k,sc,sl,sw,uf,st,sst); for(uint32_t i=0;i<sst&&i<8;i++) printf("%u ",szs[i]); printf("] ntex %u vc %d\n",ntx,vc);} 
    if(vc) {printf("vertex colours, stop\n"); return 0;} if(sl) B.u(); }
  uint32_t ntc=B.u(); printf(" n tex coord %u\n",ntc); for(uint32_t i=0;i<ntc;i++) B.d();
  printf(" end at bit %zu\n",B.p);
 }
}
