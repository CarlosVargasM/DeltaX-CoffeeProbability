# Native CAF2021 v1.1; execute each case in a fresh R process.
args <- commandArgs(trailingOnly=TRUE)
if(length(args)!=3L) stop("Usage: Rscript run_caf2021.R SOURCE_DIR SITE_INIT OUTPUT_RDS")
root <- normalizePath(args[1],mustWork=TRUE)
init <- normalizePath(args[2],mustWork=TRUE)
out <- file.path(normalizePath(dirname(args[3]),mustWork=TRUE),basename(args[3]))
setwd(root)
source(init)
# Original Fortran fixed dimensions. Reject unsafe input rather than truncate.
stopifnot(length(params)==200L, identical(dim(matrix_weather),c(10000L,8L)),
          length(NDAYS)==1L, NDAYS>=1L, NDAYS<=nrow(matrix_weather),
          identical(dim(calendar_fert),c(100L,3L)),
          identical(dim(calendar_prunC),c(100L,3L)),
          identical(dim(calendar_prunT),c(3L,100L,3L)),
          identical(dim(calendar_thinT),c(3L,100L,3L)))
output <- run_model()
stopifnot(is.matrix(output), nrow(output)==NDAYS, ncol(output)==NOUT)
if(length(outputNames)==ncol(output)) colnames(output)<-outputNames
saveRDS(list(model="CAF2021",version="1.1",site_initialisation=basename(init),
             locally_validated=FALSE,days=NDAYS,output=output,units=yUnits),out)
cat("CAF_NATIVE_RESULT",basename(init),"days",nrow(output),"variables",ncol(output),
    "finite_values",sum(is.finite(output)),"total_values",length(output),"\n")
if(!all(is.finite(output))) stop("Nonfinite output: inspect original model and data")
