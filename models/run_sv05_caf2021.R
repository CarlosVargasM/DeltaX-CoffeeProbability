args <- commandArgs(TRUE)
stopifnot(length(args)%in%c(4L,5L))
mode <- if(length(args)==5L) args[5] else 'shade'
stopifnot(mode %in% c('shade','full_sun'))
root <- normalizePath(args[1]); weather <- normalizePath(args[2]); inputs <- normalizePath(args[3]); out <- normalizePath(args[4],mustWork=TRUE)
d <- read.csv(weather); s <- jsonlite::fromJSON(inputs,simplifyVector=FALSE)$soil
stopifnot(nrow(d)==485,all(complete.cases(d)))
depth <- c(.05,.10,.15,.30,.40,1.0)
val <- function(k) vapply(s[[k]],function(x) as.numeric(x$value),numeric(1))
avg <- function(k) sum(val(k)*depth)/sum(depth)
# Mineral particle density 2.65 kg/dm3 is a scenario assumption, not a measurement.
porosity <- 1-avg("bdod")/2.65
fc <- avg("wv0033")/100; wp <- avg("wv1500")/100
stopifnot(0<wp,wp<fc,fc<porosity)
setwd(root)
# Native E and PS cases share the original AC fertilizer treatment.
# The PS case has no tree management; the shade case retains original density and Inga physiology.
if(mode=="shade"){
 source("initialisation/initialise_CAF2021_Turrialba_01_E_AC.R")
 params <- set_par_speciesT(1,"Inga",p.old=params)
}else{
 source("initialisation/initialise_CAF2021_Turrialba_19_PS_AC.R")
}
density_indices <- match(paste0("TREEDENS0(",1:3,")"),names_params)
stopifnot(!anyNA(density_indices))
if(mode=="full_sun")stopifnot(all(params[density_indices]==0))
stopifnot(all(c("WCST","FWCFC","FWCWP","ROOTD","LAT")%in%names_params))
params <- set_par(c("WCST","FWCFC","FWCWP","ROOTD","LAT"),c(porosity,fc/porosity,wp/porosity,2,13.77175))
# Original dry/wet thresholds retained subject to ordering; no fitting.
stopifnot(params[match("FWCAD",names_params)] <= wp/porosity,params[match("FWCWET",names_params)] >= fc/porosity)
# Shift original management calendar by 25 years to preserve its relative years; not observed SV05 management.
shift <- function(x){ii<-x[,1]>0;x[ii,1]<-x[ii,1]+25;x}
calendar_fert <- shift(calendar_fert); calendar_prunC<-shift(calendar_prunC)
for(i in seq_len(dim(calendar_prunT)[1])){calendar_prunT[i,,]<-shift(calendar_prunT[i,,]);calendar_thinT[i,,]<-shift(calendar_thinT[i,,])}
dates <- as.Date(d$date)
NDAYS <- as.integer(nrow(d));matrix_weather<-matrix(0,10000L,8L)
# Actual vapour pressure from daily RH and mean temperature (kPa).
vp <- d$RH2M/100*0.6108*exp(17.27*d$T2M/(d$T2M+237.3))
matrix_weather[seq_len(NDAYS),] <- cbind(as.integer(format(dates,"%Y")),as.integer(format(dates,"%j")),d$ALLSKY_SFC_SW_DWN,d$T2M_MIN,d$T2M_MAX,vp,d$WS2M,d$PRECTOTCORR)
stopifnot(length(params)==181L)
x<-run_model(p=c(as.double(params),rep(0,19L)))
stopifnot(nrow(x)==NDAYS,ncol(x)==NOUT,all(is.finite(x)))
colnames(x)<-outputNames
write.csv(data.frame(date=dates,x,check.names=FALSE),file.path(out,"daily.csv"),row.names=FALSE)
write.csv(data.frame(variable=outputNames,unit=outputUnits),file.path(out,"units.csv"),row.names=FALSE)
saveRDS(list(output=x,parameters=setNames(params,names_params),weather=matrix_weather[seq_len(NDAYS),],units=outputUnits),file.path(out,"native.rds"))
v<-c("Shade_f","harvDM_f_hay","Cabg_f","CabgT_f","WA_f","C_f","CT_f")
metrics<-lapply(v,function(k){z<-x[,k];list(variable=k,unit=outputUnits[match(k,outputNames)],min=min(z),max=max(z),mean=mean(z),last=tail(z,1))})
if(mode=="full_sun")stopifnot(all(abs(x[,"Shade_f"])<1e-9),all(abs(x[,"CabgT_f"])<1e-9))
report<-list(model="CAF2021 v1.1",scenario=mode,scope="Paired regional weather and SV05 reference soil; native E/PS reference management, not field inventory or a named full-sun pilot",initial_tree_density_per_ha=params[density_indices]*10000,days=NDAYS,variables=ncol(x),weather=basename(weather),soil=list(depth_m=2,porosity=porosity,field_capacity=fc,wilting_point=wp),metrics=metrics)
jsonlite::write_json(report,file.path(out,"summary.json"),auto_unbox=TRUE,pretty=TRUE,digits=12)
cat("SV05_CAF ",jsonlite::toJSON(report,auto_unbox=TRUE,digits=12),"\n",sep="")
