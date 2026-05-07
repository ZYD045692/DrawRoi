package com.entity.vo;

import lombok.Data;
import java.util.List;

@Data
public class PageResult<T> {
    private List<T> list;
    private Pagination pagination;

    @Data
    public static class Pagination {
        private int page;
        private int pageSize;
        private long total;
        private int totalPages;
    }

    public static <T> PageResult<T> of(List<T> list, int page, int pageSize, long total) {
        PageResult<T> result = new PageResult<>();
        result.setList(list);
        Pagination p = new Pagination();
        p.setPage(page);
        p.setPageSize(pageSize);
        p.setTotal(total);
        p.setTotalPages(pageSize == 0 ? 0 : (int) Math.ceil((double) total / pageSize));
        result.setPagination(p);
        return result;
    }
}
