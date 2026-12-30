// Offline ZX0 shortest-path approximation. Keep K last-offset alternatives
// for both match and literal states. Exact bit cost per transition.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <iterator>
#include <vector>
using namespace std;
constexpr int K=64, INF=1000000000;
struct State { int bits=INF,prev=-1,pk=-1,slot=-1,dist=1,len=0;char kind='?'; };
using Beam=array<State,K>;
struct Candidate{int dist,len;};
static int gsize(int v){assert(v>0);return 2*(31-__builtin_clz((unsigned)v))+1;}
static void update(Beam& b, State s){
 if(s.bits>=b.back().bits)return;
 int i=0;
 for(;i<K&&b[i].bits<INF;i++)if(b[i].dist==s.dist){
  if(b[i].bits<=s.bits)return;
  for(int j=i;j<K-1;j++)b[j]=b[j+1];
  b.back()=State{};break;
 }
 // Equal costs retain earlier deterministic choice.
 i=K-1;while(i>0&&s.bits<b[i-1].bits){b[i]=b[i-1];--i;}
 b[i]=s;
}
int main(int argc,char**argv){
 assert(argc==3);int validEnd=stoi(argv[1]),start=stoi(argv[2]);
 vector<unsigned char> data((istreambuf_iterator<char>(cin)),{});
 int n=data.size();assert(0<validEnd&&validEnd<=start&&start<n&&n<=65536);
 auto valid=[&](int i){return i<validEnd||i>=start;};
 vector<vector<Candidate>> candidates(n);
 vector<int> next(n+1),row(n+1);
 for(int p=n-1;p>=start+1;--p){
  for(int j=max(0,p-32640);j<p;++j)row[j]=valid(j)&&data[p]==data[j]?1+next[j+1]:0;
  // Retain a few nearest distances in each Elias-offset cost class,
  // plus every distance that extends the longest match.
  int maxlen=1, counts[9]={};
  for(int d=1;d<=min(p,32640);++d){
   int l=row[p-d]; if(l<2)continue;
   int c=(gsize((d-1)/128+1)-1)/2;
   if(l>maxlen||counts[c]<24){candidates[p].push_back({d,l});maxlen=max(maxlen,l);counts[c]++;}
  }
  swap(row,next);
 }
 vector<Beam> lit(n+1),match(n+1);
 for(int p=start+1;p<=n;p++){
  update(lit[p],{(p-start)*8+gsize(p-start),start,-1,-1,1,p-start,'L'});
  for(int j=p-1;j>start;j--){
   int l=p-j,cost=1+gsize(l)+8*l;
   if(match[j][0].bits+cost>=lit[p].back().bits)continue;
   for(int k=0;k<K;k++){
    auto& s=match[j][k];if(s.bits+cost>=lit[p].back().bits)break;
    update(lit[p],{s.bits+cost,j,1,k,s.dist,l,'L'});
   }
  }
  if(p==n)break;
  int pk=lit[p][0].bits<=match[p][0].bits?0:1;
  auto& orig=(pk==0?lit[p]:match[p])[0];
  for(auto c:candidates[p]){
   int base=orig.bits+gsize((c.dist-1)/128+1)+8;
   for(int l=2;l<=c.len;l++)update(match[p+l],{base+gsize(l-1),p,pk,0,c.dist,l,'N'});
  }
  for(int k=0;k<K;k++){
   auto& s=lit[p][k];if(s.bits==INF)break;
   int d=s.dist,l=0;
   if(d<=p)while(p+l<n&&valid(p+l-d)&&data[p+l]==data[p+l-d])++l;
   for(int len=1;len<=l;len++)update(match[p+len],{s.bits+1+gsize(len),p,0,k,d,len,'R'});
  }
 }
 int p=n,pk=lit[n][0].bits<=match[n][0].bits?0:1,slot=0;
 vector<State> tokens;
 while(p>start){
  auto s=(pk==0?lit[p]:match[p])[slot];
  assert(s.prev>=start&&s.prev<p&&s.len==p-s.prev);
  tokens.push_back(s);p=s.prev;pk=s.pk;slot=s.slot;
 }
 reverse(tokens.begin(),tokens.end());
 for(auto s:tokens)cout<<s.kind<<" "<<s.len<<" "<<s.dist<<"\n";
}
