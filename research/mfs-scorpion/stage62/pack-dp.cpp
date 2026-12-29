// Offline shortest-path ZX0 parser, retaining the best literal and match
// state at each position. Last offset is preserved in each state; pruning
// other offsets makes it heuristic, not a proof of globally optimal packing.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <iterator>
#include <limits>
#include <vector>
using namespace std;
struct State { int bits=1000000000, prev=-1, prevkind=-1, dist=1, len=0; char kind='?'; };
struct Candidate {int dist,len;};
static int gsize(int v){assert(v>0);return 2*(31-__builtin_clz((unsigned)v))+1;}
int main(){
 vector<unsigned char> data((istreambuf_iterator<char>(cin)),{});
 int n=data.size();assert(n>0&&n<=32768);
 // For every position, nearest distance for each possible match length.
 // Rolling LCP rows avoid quadratic memory and long zero-run rescans.
 vector<vector<Candidate>> candidates(n);
 vector<int> next(n+1),row(n+1);
 for(int p=n-1;p>=1;--p){
  for(int j=0;j<p;++j)row[j]=data[p]==data[j]?1+next[j+1]:0;
  int maxlen=1;
  for(int d=1;d<=min(p,32640);++d){
   int l=row[p-d];
   if(l>maxlen){candidates[p].push_back({d,l});maxlen=l;}
  }
  swap(row,next);
 }
 vector<State> lit(n+1),match(n+1);
 auto update=[](State& s,int bits,int prev,int pk,int d,int len,char k){
  if(bits<s.bits)s={bits,prev,pk,d,len,k};
 };
 for(int p=1;p<=n;++p){
  update(lit[p],p*8+gsize(p),0,-1,1,p,'L');
  for(int j=1;j<p;++j)if(match[j].prev>=0){
   int l=p-j;update(lit[p],match[j].bits+1+gsize(l)+8*l,j,1,match[j].dist,l,'L');
  }
  if(p==n)break;
  int pk=lit[p].bits<=match[p].bits?0:1;
  const State& orig=pk==0?lit[p]:match[p];
  int low=2;
  for(auto c:candidates[p]){
   int base=orig.bits+gsize((c.dist-1)/128+1)+8;
   for(int l=low;l<=c.len;++l)update(match[p+l],base+gsize(l-1),p,pk,c.dist,l,'N');
   low=c.len+1;
  }
  int d=lit[p].dist,l=0;
  if(d<=p)while(p+l<n&&data[p+l]==data[p+l-d])++l;
  for(int len=1;len<=l;++len)update(match[p+len],lit[p].bits+1+gsize(len),p,0,d,len,'R');
 }
 int k=lit[n].bits<=match[n].bits?0:1,p=n;
 vector<State> tokens;
 while(p){
  State s=k==0?lit[p]:match[p];
  assert(s.prev>=0&&s.prev<p&&s.len==p-s.prev);
  tokens.push_back(s);p=s.prev;k=s.prevkind;
 }
 reverse(tokens.begin(),tokens.end());
 for(auto s:tokens)cout<<s.kind<<" "<<s.len<<" "<<s.dist<<"\n";
}
