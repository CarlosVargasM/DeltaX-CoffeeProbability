# Aplica los modelos Embrapa originales de cinco bandas (4 por nivel, 12 en total) a la serie de cada territorio de DeltaX y, como control, a las muestras de Brasil con el mismo suavizado mensual.
# Los modelos «NDVI-NDWI» no sirven para esto: usan las 1.125 variables, no solo esas dos.
# Uso: Rscript embrapa_en_salvador.R <carpeta embrapa> <carpeta con br_bandas_*.csv y sv_bandas.csv> <nivel 1..3> <salida.csv>
a<-commandArgs(TRUE); B<-a[1]; l<-as.integer(a[3]); run<-c(17126235602,17125352718,17126435243)[l]; D<-file.path(B,format(run,scientific=FALSE),"output_data/models/allyear",paste0("level_",l))
pre<-function(f,x){ n<-nrow(x); V<-matrix(0L,n,f$nclass); M<-as.matrix(x[,names(f$xlevels)])
 for(t in seq_len(f$ntree)){ p<-rep(1L,n); repeat{ s<-f$nodestatus[p,t]; q<-which(s==1L); if(!length(q))break; i<-p[q]; iz<-M[cbind(q,f$bestvar[i,t])]<=f$xbestsplit[i,t]; p[q]<-ifelse(iz,f$treemap[cbind(i,1L,t)],f$treemap[cbind(i,2L,t)]) }; z<-cbind(seq_len(n),f$nodepred[p,t]); V[z]<-V[z]+1L }; V/f$ntree }
b<-read.csv(file.path(a[2],paste0("br_bandas_",l,".csv"))); s<-read.csv(file.path(a[2],"sv_bandas.csv")); o<-NULL
for(g in list.files(D,"^RF_Model_band_")){ m<-readRDS(file.path(D,g)); k<-sub(".*_(0\\.[0-9])_2023.rds","\\1",g); v<-pre(m$forest,b); e<-m$classes[max.col(v,ties.method="first")]
 for(c in m$classes) o<-rbind(o,data.frame(nivel=l,modelo=k,giro=0,swir='',lugar="Brasil",real=c,n=sum(b$t==c),clase=m$classes,parte=sapply(m$classes,function(q)mean(e[b$t==c]==q)),votos=mean(apply(v[b$t==c,,drop=FALSE],1,max))))
 v<-pre(m$forest,s); e<-m$classes[max.col(v,ties.method="first")]; for(t in unique(s$t)) for(r in c(0,6)) for(w in c('B11','B12')){ i<-s$t==t&s$giro==r&s$swir==w; o<-rbind(o,data.frame(nivel=l,modelo=k,giro=r,swir=w,lugar=t,real="",n=sum(i),clase=m$classes,parte=sapply(m$classes,function(q)mean(e[i]==q)),votos=mean(apply(v[i,,drop=FALSE],1,max)))) } }
o$parte<-round(o$parte,4); o$votos<-round(o$votos,3); write.csv(o,a[4],row.names=FALSE)
