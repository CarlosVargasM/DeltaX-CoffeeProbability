args<-commandArgs(TRUE);stopifnot(length(args)%in%c(3L,4L));mode<-if(length(args)==4L)args[4]else "shade";stopifnot(mode%in%c("shade","full_sun"))
weather<-normalizePath(args[1]);inputs<-normalizePath(args[2]);out<-normalizePath(args[3],mustWork=TRUE)
library(DynACof);Sys.setenv(TZ="UTC")
d<-read.csv(weather);s<-jsonlite::fromJSON(inputs,simplifyVector=FALSE)$soil
stopifnot(nrow(d)==485,all(complete.cases(d)))
depth<-c(50,100,150,300,400,1000)
val<-function(k)vapply(s[[k]],function(x)as.numeric(x$value),numeric(1))
layers<-list(1:3,4:5,6)
fc<-vapply(layers,function(i)sum(val("wv0033")[i]/100*depth[i]),numeric(1))
wp<-vapply(layers,function(i)sum(val("wv1500")[i]/100*depth[i]),numeric(1))
porosity<-1-sum(val("bdod")*depth)/sum(depth)/2.65
stopifnot(all(fc>wp),porosity>max(val("wv0033")/100))
p<-file.path(out,"inputs");dir.create(p,showWarnings=FALSE)
write.table(data.frame(Date=d$date,Tair=d$T2M,Tmax=d$T2M_MAX,Tmin=d$T2M_MIN,Rain=d$PRECTOTCORR,RH=d$RH2M,RAD=d$ALLSKY_SFC_SW_DWN,WindSpeed=d$WS2M,Pressure=d$PS*10),file.path(p,"2-Meteorology.txt"),sep="\t",row.names=FALSE,quote=FALSE)
writeLines('site <- function(){ x<-DynACof::site(); x$Location<-"SV-05 reference"; x$Start_Date<-"2025/01/01"; x$Latitude<-13.77175; x$Longitude<--88.198333; x$Elevation<-1425; x$CO2<-400; x }',file.path(p,"1-Site.R"))
writeLines(sprintf('soil <- function(){ x<-DynACof::soil(); x$TotalDepth<-2; x$Wm1<-%.12f; x$Wm2<-%.12f; x$Wm3<-%.12f; x$Wf1<-%.12f; x$Wf2<-%.12f; x$Wf3<-%.12f; x$EWMtot<-%.12f; x$PoreFrac<-%.12f; x }',wp[1],wp[2],wp[3],fc[1],fc[2],fc[3],sum(fc-wp),porosity),file.path(p,"3-Soil.R"))
# Model original Caturra/Erythrina scenario, not a claimed SV05 cultivar/species inventory.
# Set simulation age interval 1-2 to avoid default seq(1,41,length.out=2) across two calendar years.
coffee_code <- if(mode=="shade") 'coffee <- function(){ x<-DynACof::coffee(); x$AgeCoffeeMin<-1; x$AgeCoffeeMax<-2; x$Height_Coffee<-2.16; x }' else 'coffee <- function(){ x<-DynACof::coffee(); x$AgeCoffeeMin<-1; x$AgeCoffeeMax<-2; x$Height_Coffee<-2.16; x$Shade<-0; x$ShadeType<-5; x }'
writeLines(coffee_code,file.path(p,"4-Coffee.R"))
writeLines('Tree <- function(){ DynACof::Tree() }',file.path(p,"5-Tree.R"))
period<-as.POSIXct(c("2025-01-01","2026-04-30"),tz="UTC")
res<-DynACof::DynACof(Period=period,WriteIt=FALSE,parallel=FALSE,Inpath=p,FileName=list(Site="1-Site.R",Meteo="2-Meteorology.txt",Soil="3-Soil.R",Coffee="4-Coffee.R",Tree=if(mode=="shade")"5-Tree.R" else NULL))
x<-as.data.frame(res$Sim)
stopifnot(nrow(x)==485,all(c("GPP","NPP","LAI","W_tot")%in%names(x)),abs(res$Parameters$Wf1-fc[1])<1e-6,abs(res$Parameters$Latitude-13.77175)<1e-6)
v<-c("GPP","NPP","LAI","W_tot","LAI_Tree","Stocking_Tree","Harvest_Fruit","Harvest_Maturity")
# Preserve native output before evaluating numerical validity.
write.csv(data.frame(date=d$date,x,check.names=FALSE),file.path(out,"daily.csv"),row.names=FALSE)
saveRDS(res,file.path(out,"native.rds"))
diagnostics<-lapply(intersect(v,names(x)),function(k){
 z<-x[[k]];list(variable=k,finite=sum(is.finite(z)),na=sum(is.na(z)&!is.nan(z)),nan=sum(is.nan(z)),inf=sum(is.infinite(z)),first_nonfinite=if(any(!is.finite(z)))d$date[which(!is.finite(z))[1]] else NULL)
})
cat("SV05_DYNACOF_DIAGNOSTICS ",jsonlite::toJSON(diagnostics,auto_unbox=TRUE),"\n",sep="")
jsonlite::write_json(diagnostics,file.path(out,"diagnostics.json"),auto_unbox=TRUE,pretty=TRUE)
metrics<-lapply(intersect(v,names(x)),function(k){
 z<-x[[k]]
 # Upstream R/2-coffee_model.R explicitly assigns NA_real_ on non-harvest days.
 if(k=="Harvest_Fruit"){
   stopifnot(!any(is.nan(z)|is.infinite(z)))
   stopifnot(all(is.na(z)==is.na(x$Date_harvest)))
 }else stopifnot(all(is.finite(z)))
 good<-is.finite(z);n<-sum(good)
 list(variable=k,finite_days=n,not_applicable_days=length(z)-n,min=if(n)min(z[good])else NULL,max=if(n)max(z[good])else NULL,mean=if(n)mean(z[good])else NULL,last=if(is.finite(tail(z,1)))tail(z,1)else NULL)
})
write.csv(data.frame(date=d$date,x,check.names=FALSE),file.path(out,"daily.csv"),row.names=FALSE)
saveRDS(res,file.path(out,"native.rds"))
if(mode=="full_sun")stopifnot(identical(res$Parameters$Tree_Species,"No_Shade"),all(x$LAI_Tree==0),all(x$Stocking_Tree==0))
report<-list(model="DynACof 1.5.1",scenario=mode,scope="Paired regional weather and SV05 reference soil; original Aquiares Caturra/Erythrina reference (shade) or native No_Shade (full sun), not field inventory or a named full-sun pilot; CO2 400 ppm reference; height 2.16 m",days=nrow(x),variables=ncol(x),weather=basename(weather),soil=list(depth_m=2,layers_mm=c(300,700,1000),field_capacity_mm=fc,wilting_point_mm=wp,porosity=porosity),metrics=metrics)
jsonlite::write_json(report,file.path(out,"summary.json"),auto_unbox=TRUE,pretty=TRUE,digits=12,null="null")
cat("SV05_DYNACOF ",jsonlite::toJSON(report,auto_unbox=TRUE,digits=12),"\n",sep="")
