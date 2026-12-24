#include <stdlib.h>
#include <string.h>
// 음절 단위 전역 정렬: 초·중·종성 같은 수로 점수
static int sim(int a,int b){ if(a==b)return 6; if(a>=0xAC00&&a<=0xD7A3&&b>=0xAC00&&b<=0xD7A3){int x=a-0xAC00,y=b-0xAC00;int s=(x/588==y/588)+(x%588/28==y%588/28)+(x%28==y%28);return s==2?3:s==1?-1:-4;}return -4;}
void align(const int*a,int n,const int*b,int m,int*out){
  unsigned char*T=malloc((size_t)(n+1)*(m+1));int*p=malloc(4*(m+1)),*q=malloc(4*(m+1));const int g=-2;
  for(int j=0;j<=m;j++){p[j]=g*j;T[j]=2;}
  for(int i=1;i<=n;i++){q[0]=g*i;T[(size_t)i*(m+1)]=1;for(int j=1;j<=m;j++){int d=p[j-1]+sim(a[i-1],b[j-1]),u=p[j]+g,l=q[j-1]+g;int v=d,t=0;if(u>v){v=u;t=1;}if(l>v){v=l;t=2;}q[j]=v;T[(size_t)i*(m+1)+j]=t;}int*z=p;p=q;q=z;}
  int i=n,j=m;for(int k=0;k<n;k++)out[k]=-1;
  while(i>0||j>0){int t=T[(size_t)i*(m+1)+j];if(i==0)t=2;else if(j==0)t=1;if(t==0){i--;j--;out[i]=j;}else if(t==1)i--;else j--;}
  free(T);free(p);free(q);}
