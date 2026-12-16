# Native CAF2021 v1.1; execute each case in a fresh R process.
args <- commandArgs(trailingOnly=TRUE)
if(length(args)!=3L) stop("Usage: Rscript run_caf2021.R SOURCE_DIR SITE_INIT OUTPUT_RDS")
root <- normalizePath(args[1],mustWork=TRUE)
init <- normalizePath(args[2],mustWork=TRUE)
out <- file.path(normalizePath(dirname(args[3]),mustWork=TRUE),basename(args[3]))
setwd(root)
source(init)
cat("CAF_INPUT_DIMENSIONS", "params",length(params),"weather",paste(dim(matrix_weather),collapse="x"),"fert",paste(dim(calendar_fert),collapse="x"),"prunC",paste(dim(calendar_prunC),collapse="x"),"prunT",paste(dim(calendar_prunT),collapse="x"),"thinT",paste(dim(calendar_thinT),collapse="x"),"NDAYS",NDAYS,"\n")
cat("CAF_RUN_MODEL_FORMALS\n",paste(deparse(formals(run_model)),collapse="\n"),"\n")
# Original Fortran fixed dimensions. Reject unsafe input rather than truncate.
stopifnot(length(params)>0L, identical(dim(matrix_weather),c(10000L,8L)),
          length(NDAYS)==1L, NDAYS>=1L, NDAYS<=nrow(matrix_weather),
          identical(dim(calendar_fert),c(100L,3L)),
          identical(dim(calendar_prunC),c(100L,3L)),
          identical(dim(calendar_prunT),c(3L,100L,3L)),
          identical(dim(calendar_thinT),c(3L,100L,3L)))
wrapper <- formals(run_model)
stopifnot(all(c("p","w","calf","calpC","calpT","caltT","n") %in% names(wrapper)))
# Check the actual native argument, not the unexpanded site parameter vector.
penv <- new.env(parent=environment(run_model))
p_native <- eval(wrapper$p, envir=penv)
stopifnot(is.double(p_native),length(p_native)==181L)
# Original set_params reads only 1:181; reserve unused ABI slots without changing model inputs.
output <- run_model(p=c(p_native, rep(0,19L)))
stopifnot(is.matrix(output), nrow(output)==NDAYS, ncol(output)==NOUT)
if(length(outputNames)==ncol(output)) colnames(output)<-outputNames
saveRDS(list(model="CAF2021",version="1.1",site_initialisation=basename(init),
             locally_validated=FALSE,days=NDAYS,output=output,units=yUnits),out)
cat("CAF_NATIVE_RESULT",basename(init),"days",nrow(output),"variables",ncol(output),
    "finite_values",sum(is.finite(output)),"total_values",length(output),"\n")
if(!all(is.finite(output))) stop("Nonfinite output: inspect original model and data")
