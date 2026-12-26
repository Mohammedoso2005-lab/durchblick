import sys; from idc_index import IDCClient
c=IDCClient(); c.download_from_selection(seriesInstanceUID=[sys.argv[1]],downloadDir=sys.argv[2],dirTemplate='')
