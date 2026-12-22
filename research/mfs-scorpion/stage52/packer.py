def pack(data):
 n=len(data);cost=[0]*(n+1);choice=[None]*n
 for i in range(n-1,-1,-1):
  best=10**9
  for length in range(1,min(127,n-i)+1):
   v=1+length+cost[i+length]
   if v<best:best=v;choice[i]=(length,0)
  for j in range(max(0,i-2047),i):
   count=0
   while count<min(18,n-i) and data[j+count]==data[i+count]:count+=1
   for length in range(3,count+1):
    v=2+cost[i+length]
    if v<best:best=v;choice[i]=(length,i-j)
  cost[i]=best
 out=[];i=0
 while i<n:
  length,distance=choice[i]
  if distance:out.append(bytes([0x80+((length-3)<<3)+(distance>>8),distance&255]))
  else:out.append(bytes([length])+data[i:i+length])
  i+=length
 assert sum(map(len,out))==cost[0]
 return out
